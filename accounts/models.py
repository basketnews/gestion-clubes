from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone


class SocioManager(models.Manager):
    def activos(self):
        return self.filter(estado='ACTIVO')
    
    def pendientes(self):
        return self.filter(estado='PENDIENTE')


class Socio(models.Model):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('ACTIVO', 'Activo'),
        ('INACTIVO', 'Inactivo'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='socio')
    telefono = models.CharField(
        max_length=20,
        validators=[RegexValidator(r'^\+?[\d\s\-]+$', 'Número de teléfono inválido')],
        blank=True
    )
    fecha_nacimiento = models.DateField(null=True, blank=True)
    documento = models.CharField(max_length=20, unique=True, help_text='DNI sin puntos')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    fecha_alta = models.DateTimeField(auto_now_add=True)
    fecha_baja = models.DateTimeField(null=True, blank=True)
    
    objects = SocioManager()
    
    class Meta:
        ordering = ['-fecha_alta']
        verbose_name = 'Socio'
        verbose_name_plural = 'Socios'
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"
    
    @property
    def nombre_completo(self):
        return self.user.get_full_name() or self.user.username
    
    @property
    def email(self):
        return self.user.email
    
    def activar(self):
        self.estado = 'ACTIVO'
        self.save()
    
    def desactivar(self):
        self.estado = 'INACTIVO'
        self.fecha_baja = timezone.now()
        self.save()
