"""
Tests para modelos del club
"""
import pytest
from django.contrib.auth.models import User
from datetime import date
from accounts.models import Socio
from activities.models import Actividad, Horario, Inscripcion
from payments.models import Cuota
from communications.models import Comunicacion, ComunicacionDestino
from teachers.models import Profesor
from public_site.models import Banner, ConfiguracionClub


@pytest.fixture
def user(db):
    """Crea un usuario de prueba."""
    return User.objects.create_user(
        username='testuser',
        email='test@test.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )


@pytest.fixture
def socio(user):
    """Crea un socio de prueba."""
    return Socio.objects.create(
        user=user,
        documento='12345678',
        telefono='1234567890',
        estado='ACTIVO'
    )


@pytest.fixture
def profesor(db):
    """Crea un profesor de prueba."""
    return Profesor.objects.create(
        nombre='Profesor Test',
        disciplina='Test',
        bio='Profesor de prueba',
        activo=True
    )


@pytest.fixture
def actividad(profesor):
    """Crea una actividad de prueba."""
    return Actividad.objects.create(
        nombre='Natación',
        descripcion='Clases de natación',
        precio=5000,
        frecuencia_pago='MENSUAL',
        profesor=profesor,
        activa=True
    )


@pytest.mark.django_db
class TestSocioModel:
    """Tests para el modelo Socio."""
    
    def test_socio_creado(self, user):
        socio = Socio.objects.create(
            user=user,
            documento='87654321',
            estado='PENDIENTE'
        )
        assert socio.pk is not None
        assert socio.estado == 'PENDIENTE'
        assert socio.nombre_completo == 'Test User'
    
    def test_activar_socio(self, socio):
        assert socio.estado == 'ACTIVO'
        socio.desactivar()
        socio.refresh_from_db()
        assert socio.estado == 'INACTIVO'
        assert socio.fecha_baja is not None
        
        socio.activar()
        socio.refresh_from_db()
        assert socio.estado == 'ACTIVO'
    
    def test_socio_activos_manager(self, socio):
        activos = Socio.objects.activos()
        assert activos.count() >= 1
        assert socio in activos


@pytest.mark.django_db
class TestActividadModel:
    """Tests para el modelo Actividad."""
    
    def test_actividad_creada(self, actividad):
        assert actividad.pk is not None
        assert actividad.nombre == 'Natación'
        assert actividad.precio == 5000
        assert actividad.activa is True
    
    def test_actividad_str(self, actividad):
        assert str(actividad) == 'Natación'


@pytest.mark.django_db
class TestHorarioModel:
    """Tests para el modelo Horario."""
    
    def test_horario_creado(self, actividad):
        horario = Horario.objects.create(
            actividad=actividad,
            dia_semana=0,  # Lunes
            hora_inicio='08:00',
            hora_fin='09:00',
            lugar='Piscina'
        )
        assert horario.pk is not None
        assert horario.dia_semana == 0
        assert 'Lunes' in str(horario)
        assert '08:00' in str(horario)


@pytest.mark.django_db
class TestCuotaModel:
    """Tests para el modelo Cuota."""
    
    def test_cuota_creada(self, socio):
        cuota = Cuota.objects.create(
            socio=socio,
            mes=3,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 4, 10),
            estado='PENDIENTE'
        )
        assert cuota.pk is not None
        assert cuota.estado == 'PENDIENTE'
        assert cuota.esta_vencida is False
    
    def test_cuota_vencida(self, socio):
        cuota = Cuota.objects.create(
            socio=socio,
            mes=1,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 1, 10),
            estado='PENDIENTE'
        )
        # La cuota venció en enero, hoy es marzo 2026
        assert cuota.esta_vencida is True
    
    def test_cuota_pagada(self, socio):
        cuota = Cuota.objects.create(
            socio=socio,
            mes=3,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 4, 10)
        )
        cuota.marcar_pagada()
        cuota.refresh_from_db()
        assert cuota.estado == 'PAGADA'
        assert cuota.fecha_pago is not None
    
    def test_cuota_unique_together(self, socio):
        Cuota.objects.create(
            socio=socio,
            mes=3,
            anio=2026,
            monto=5000,
            fecha_vencimiento=date(2026, 4, 10)
        )
        with pytest.raises(Exception):  # IntegrityError
            Cuota.objects.create(
                socio=socio,
                mes=3,
                anio=2026,
                monto=5000,
                fecha_vencimiento=date(2026, 4, 10)
            )


@pytest.mark.django_db
class TestInscripcionModel:
    """Tests para el modelo Inscripcion."""
    
    def test_inscripcion_creada(self, socio, actividad):
        inscripcion = Inscripcion.objects.create(
            socio=socio,
            actividad=actividad
        )
        assert inscripcion.pk is not None
        assert inscripcion.activa is True
    
    def test_inscripcion_unique_together(self, socio, actividad):
        Inscripcion.objects.create(
            socio=socio,
            actividad=actividad
        )
        with pytest.raises(Exception):  # IntegrityError
            Inscripcion.objects.create(
                socio=socio,
                actividad=actividad
            )


@pytest.mark.django_db
class TestComunicacionModel:
    """Tests para el modelo Comunicacion."""
    
    def test_comunicacion_creada(self):
        com = Comunicacion.objects.create(
            titulo='Test',
            contenido='Contenido de prueba',
            tipo_destino='GENERAL'
        )
        assert com.pk is not None
        assert str(com) == 'Test'
    
    def test_comunicacion_destino(self, socio):
        com = Comunicacion.objects.create(
            titulo='Test',
            contenido='Contenido',
            tipo_destino='GENERAL'
        )
        destino = ComunicacionDestino.objects.create(
            comunicacion=com,
            socio=socio
        )
        assert destino.leida is False
        assert destino.leida is False
        
        destino.marcar_leida()
        destino.refresh_from_db()
        assert destino.leida is True
        assert destino.fecha_lectura is not None


@pytest.mark.django_db
class TestConfiguracionClub:
    """Tests para el modelo ConfiguracionClub."""
    
    def test_config_singleton(self):
        config = ConfiguracionClub.get_config()
        assert config.pk == 1
        
        #get_config returns same instance
        config2 = ConfiguracionClub.get_config()
        assert config.pk == config2.pk
    
    def test_config_precio_cuota(self):
        config = ConfiguracionClub.get_config()
        config.precio_cuota_mensual = 5000
        config.save()
        
        config2 = ConfiguracionClub.get_config()
        assert float(config2.precio_cuota_mensual) == 5000
