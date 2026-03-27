"""
ComunicacionService - Logica de negocio para comunicaciones
"""
from typing import List
from django.db import transaction
from django.core.mail import send_mail


class ComunicacionService:
    """Servicio para manejar la lógica de negocio de comunicaciones."""

    @staticmethod
    def _send_email(subject: str, message: str, recipient_list: list[str]) -> None:
        if not recipient_list:
            return

        try:
            send_mail(
                subject=subject,
                message=message,
                from_email='noreply@gestionclubes.com',
                recipient_list=recipient_list,
                fail_silently=True,
            )
        except Exception:
            pass
    
    @staticmethod
    def enviar_general(titulo: str, contenido: str) -> 'Comunicacion':
        """
        Envía una comunicación a todos los socios activos.
        
        Args:
            titulo: Título de la comunicación
            contenido: Contenido del mensaje
            
        Returns:
            La comunicación creada con sus destinos
        """
        from communications.models import Comunicacion, ComunicacionDestino
        from accounts.models import Socio
        
        with transaction.atomic():
            comunicacion = Comunicacion.objects.create(
                titulo=titulo,
                contenido=contenido,
                tipo_destino='GENERAL'
            )
            
            socios = Socio.objects.activos()
            destinos = [
                ComunicacionDestino(
                    comunicacion=comunicacion,
                    socio=socio
                )
                for socio in socios
            ]
            ComunicacionDestino.objects.bulk_create(destinos)

            ComunicacionService._send_email(
                subject=titulo,
                message=contenido,
                recipient_list=[socio.email for socio in socios if socio.email],
            )

        return comunicacion
    
    @staticmethod
    def enviar_individual(socio_id: int, titulo: str, contenido: str) -> 'Comunicacion':
        """
        Envía una comunicación a un socio específico.
        
        Args:
            socio_id: ID del socio
            titulo: Título de la comunicación
            contenido: Contenido del mensaje
            
        Returns:
            La comunicación creada con su destino
        """
        from communications.models import Comunicacion, ComunicacionDestino
        from accounts.models import Socio
        
        socio = Socio.objects.get(pk=socio_id)
        
        with transaction.atomic():
            comunicacion = Comunicacion.objects.create(
                titulo=titulo,
                contenido=contenido,
                tipo_destino='INDIVIDUAL'
            )
            
            ComunicacionDestino.objects.create(
                comunicacion=comunicacion,
                socio=socio
            )

            ComunicacionService._send_email(
                subject=titulo,
                message=contenido,
                recipient_list=[socio.email] if socio.email else [],
            )

        return comunicacion

    @staticmethod
    def notificar_admins(titulo: str, contenido: str) -> 'Comunicacion':
        from django.contrib.auth.models import User
        from communications.models import Comunicacion, ComunicacionDestino

        with transaction.atomic():
            comunicacion = Comunicacion.objects.create(
                titulo=titulo,
                contenido=contenido,
                tipo_destino='GENERAL'
            )

            admins = User.objects.filter(is_staff=True).select_related('socio')
            destinos = []
            recipient_list = []

            for admin in admins:
                if admin.email:
                    recipient_list.append(admin.email)
                socio_admin = getattr(admin, 'socio', None)
                if socio_admin is not None:
                    destinos.append(
                        ComunicacionDestino(
                            comunicacion=comunicacion,
                            socio=socio_admin,
                        )
                    )

            if destinos:
                ComunicacionDestino.objects.bulk_create(destinos)

            ComunicacionService._send_email(
                subject=titulo,
                message=contenido,
                recipient_list=recipient_list,
            )

        return comunicacion
    
    @staticmethod
    def marcar_leida(destino_id: int) -> 'ComunicacionDestino':
        """
        Marca una comunicación como leída.
        
        Args:
            destino_id: ID del ComunicacionDestino
            
        Returns:
            El destino actualizado
        """
        from communications.models import ComunicacionDestino
        
        destino = ComunicacionDestino.objects.get(pk=destino_id)
        destino.marcar_leida()
        return destino
    
    @staticmethod
    def get_comunicaciones_socio(socio) -> List['ComunicacionDestino']:
        """
        Obtiene todas las comunicaciones de un socio.
        
        Args:
            socio: Instancia del Socio
            
        Returns:
            Lista de ComunicacionDestino ordenadas por fecha
        """
        from communications.models import ComunicacionDestino
        
        return ComunicacionDestino.objects.filter(
            socio=socio
        ).select_related('comunicacion').order_by('-comunicacion__fecha_envio')
    
    @staticmethod
    def get_no_leidas_count(socio) -> int:
        """
        Obtiene la cantidad de comunicaciones no leídas de un socio.
        
        Args:
            socio: Instancia del Socio
            
        Returns:
            Cantidad de comunicaciones no leídas
        """
        from communications.models import ComunicacionDestino
        
        return ComunicacionDestino.objects.filter(
            socio=socio,
            leida=False
        ).count()
