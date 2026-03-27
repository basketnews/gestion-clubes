"""
Tests para servicios del club
"""
import pytest
from django.contrib.auth.models import User
from datetime import date
from accounts.models import Socio
from payments.models import Cuota
from communications.models import Comunicacion, ComunicacionDestino
from public_site.models import ConfiguracionClub
from payments.services import CuotaService
from communications.services import ComunicacionService


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username='testuser',
        email='test@test.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )


@pytest.fixture
def socio(user):
    return Socio.objects.create(
        user=user,
        documento='12345678',
        estado='ACTIVO'
    )


@pytest.fixture
def socio_pendiente(db):
    user = User.objects.create_user(
        username='pendiente',
        email='pendiente@test.com',
        password='testpass123'
    )
    return Socio.objects.create(
        user=user,
        documento='87654321',
        estado='PENDIENTE'
    )


@pytest.fixture
def config(db):
    config = ConfiguracionClub.get_config()
    config.precio_cuota_mensual = 5000
    config.save()
    return config


@pytest.mark.django_db
class TestCuotaService:
    """Tests para CuotaService."""
    
    def test_generar_cuotas_mes(self, socio, socio_pendiente, config):
        """Test generar cuotas del mes."""
        result = CuotaService.generar_cuotas_mes(3, 2026)
        
        # Solo genera para activos, socio_pendiente no debería tener cuota
        assert result['creadas'] >= 1
        assert result['ya_existen'] == 0
        
        # Verificar que se creó la cuota
        cuota = Cuota.objects.get(socio=socio, mes=3, anio=2026)
        assert cuota.monto == 5000
        assert cuota.estado == 'PENDIENTE'
    
    def test_generar_cuotas_no_duplica(self, socio, config):
        """Test que no duplica cuotas."""
        CuotaService.generar_cuotas_mes(3, 2026)
        result = CuotaService.generar_cuotas_mes(3, 2026)
        
        assert result['creadas'] == 0
        assert result['ya_existen'] == 1
    
    def test_registrar_pago(self, socio):
        """Test registrar pago de cuota."""
        cuota = Cuota.objects.create(
            socio=socio,
            mes=3,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 4, 10)
        )
        
        cuota_service = CuotaService()
        result = cuota_service.registrar_pago(cuota.pk, 'Pago en efectivo')
        
        result.refresh_from_db()
        assert result.estado == 'PAGADA'
        assert result.fecha_pago is not None
    
    def test_marcar_vencidas(self, socio):
        """Test marcar cuotas vencidas."""
        # Crear cuota vencida
        Cuota.objects.create(
            socio=socio,
            mes=1,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 1, 10),
            estado='PENDIENTE'
        )
        
        count = CuotaService.marcar_vencidas()
        assert count >= 1
        
        cuota = Cuota.objects.get(socio=socio, mes=1, anio=2026)
        assert cuota.estado == 'VENCIDA'
    
    def test_get_estado_cuenta(self, socio):
        """Test obtener estado de cuenta."""
        # Sin cuotas
        estado = CuotaService.get_estado_cuenta(socio)
        assert estado['total_pendiente'] == 0
        assert estado['tiene_mora'] is False
        
        # Con cuota pendiente
        Cuota.objects.create(
            socio=socio,
            mes=3,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 4, 10),
            estado='PENDIENTE'
        )
        
        estado = CuotaService.get_estado_cuenta(socio)
        assert estado['total_pendiente'] == 5000
        assert estado['tiene_mora'] is False


@pytest.mark.django_db
class TestComunicacionService:
    """Tests para ComunicacionService."""
    
    def test_enviar_general(self, socio):
        """Test enviar comunicación general."""
        com = ComunicacionService.enviar_general(
            'Test General',
            'Contenido de prueba'
        )
        
        assert com.titulo == 'Test General'
        assert com.tipo_destino == 'GENERAL'
        
        # Verificar destinos
        destinos = ComunicacionDestino.objects.filter(comunicacion=com)
        assert destinos.count() >= 1
    
    def test_enviar_individual(self, socio):
        """Test enviar comunicación individual."""
        com = ComunicacionService.enviar_individual(
            socio.pk,
            'Test Individual',
            'Contenido individual'
        )
        
        assert com.tipo_destino == 'INDIVIDUAL'
        
        destino = ComunicacionDestino.objects.get(
            comunicacion=com,
            socio=socio
        )
        assert destino is not None
    
    def test_marcar_leida(self, socio):
        """Test marcar comunicación como leída."""
        com = Comunicacion.objects.create(
            titulo='Test',
            contenido='Test',
            tipo_destino='GENERAL'
        )
        destino = ComunicacionDestino.objects.create(
            comunicacion=com,
            socio=socio
        )
        
        assert destino.leida is False
        
        ComunicacionService.marcar_leida(destino.pk)
        destino.refresh_from_db()
        assert destino.leida is True
    
    def test_get_comunicaciones_socio(self, socio):
        """Test obtener comunicaciones de socio."""
        com = Comunicacion.objects.create(
            titulo='Test',
            contenido='Test',
            tipo_destino='GENERAL'
        )
        ComunicacionDestino.objects.create(
            comunicacion=com,
            socio=socio
        )
        
        comunicaciones = ComunicacionService.get_comunicaciones_socio(socio)
        assert comunicaciones.count() >= 1
    
    def test_get_no_leidas_count(self, socio):
        """Test contar no leídas."""
        com = Comunicacion.objects.create(
            titulo='Test',
            contenido='Test',
            tipo_destino='GENERAL'
        )
        ComunicacionDestino.objects.create(
            comunicacion=com,
            socio=socio,
            leida=False
        )
        
        count = ComunicacionService.get_no_leidas_count(socio)
        assert count >= 1
