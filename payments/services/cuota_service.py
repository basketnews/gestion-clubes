"""
CuotaService - Lógica de negocio para gestión de cuotas
"""
from datetime import date
from typing import Optional
from django.db import transaction
from django.utils import timezone


class CuotaService:
    """Servicio para manejar la lógica de negocio de cuotas."""
    
    @staticmethod
    def generar_cuotas_mes(mes: int, anio: int, precio: Optional[float] = None) -> dict:
        """
        Genera cuotas mensuales para todos los socios activos.
        
        Args:
            mes: Mes para generar cuotas (1-12)
            anio: Año para generar cuotas
            precio: Precio de la cuota. Si es None, usa el precio de ConfiguracionClub.
            
        Returns:
            dict con 'creadas' (int) y 'ya_existen' (int)
        """
        from payments.models import Cuota
        from accounts.models import Socio
        from public_site.models import ConfiguracionClub
        
        if precio is None:
            config = ConfiguracionClub.get_config()
            precio = float(config.precio_cuota_mensual or 0)
        
        if not precio:
            raise ValueError("No hay un precio de cuota definido")
        
        # Fecha de vencimiento (día 10 del mes siguiente)
        if mes == 12:
            fecha_venc = date(anio + 1, 1, 10)
        else:
            fecha_venc = date(anio, mes + 1, 10)
        
        socios = Socio.objects.activos()
        creadas = 0
        ya_existen = 0
        
        for socio in socios:
            existe = Cuota.objects.filter(socio=socio, mes=mes, anio=anio).exists()
            if existe:
                ya_existen += 1
            else:
                Cuota.objects.create(
                    socio=socio,
                    mes=mes,
                    anio=anio,
                    monto=precio,
                    fecha_vencimiento=fecha_venc,
                    estado='PENDIENTE'
                )
                creadas += 1
        
        return {'creadas': creadas, 'ya_existen': ya_existen}
    
    @staticmethod
    def registrar_pago(cuota_id: int, observaciones: str = '') -> 'Cuota':
        """
        Registra el pago de una cuota.
        
        Args:
            cuota_id: ID de la cuota
            observaciones: Observaciones opcionales
            
        Returns:
            La cuota actualizada
        """
        from payments.models import Cuota
        
        cuota = Cuota.objects.get(pk=cuota_id)
        cuota.marcar_pagada(observaciones=observaciones)
        return cuota
    
    @staticmethod
    def marcar_vencidas() -> int:
        """
        Marca como vencidas todas las cuotas pendientes cuya fecha de vencimiento
        ya pasó.
        
        Returns:
            Cantidad de cuotas marcadas como vencidas
        """
        from payments.models import Cuota
        
        hoy = timezone.now().date()
        vencidas = Cuota.objects.filter(
            estado='PENDIENTE',
            fecha_vencimiento__lt=hoy
        )
        count = vencidas.count()
        vencidas.update(estado='VENCIDA')
        return count
    
    @staticmethod
    def get_estado_cuenta(socio) -> dict:
        """
        Obtiene el estado de cuenta de un socio.
        
        Returns:
            dict con 'ultima_cuota', 'total_pendiente', 'tiene_mora'
        """
        from payments.models import Cuota
        
        cuotas = Cuota.objects.filter(socio=socio)
        ultima = cuotas.order_by('-anio', '-mes').first()
        
        pendientes = cuotas.filter(estado__in=['PENDIENTE', 'VENCIDA'])
        total_pendiente = sum(float(c.monto) for c in pendientes)
        tiene_mora = cuotas.filter(estado='VENCIDA').exists()
        
        return {
            'ultima_cuota': ultima,
            'total_pendiente': total_pendiente,
            'tiene_mora': tiene_mora
        }
