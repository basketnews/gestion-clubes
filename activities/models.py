from django.db import models
from teachers.models import Profesor


class Actividad(models.Model):
    FRECUENCIA_CHOICES = [
        ('MENSUAL', 'Mensual'),
        ('POR_HORA', 'Por Hora'),
        ('POR_CLASE', 'Por Clase'),
    ]
    
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    frecuencia_pago = models.CharField(
        max_length=20,
        choices=FRECUENCIA_CHOICES,
        default='MENSUAL'
    )
    profesor = models.ForeignKey(
        Profesor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='actividades'
    )
    imagen = models.ImageField(upload_to='actividades/', blank=True, null=True)
    activa = models.BooleanField(default=True)
    cupos_maximos = models.PositiveIntegerField(default=0, help_text='0 = sin límite')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['nombre']
        verbose_name = 'Actividad'
        verbose_name_plural = 'Actividades'
    
    def __str__(self):
        return self.nombre
    
    @property
    def inscriptos_count(self):
        return self.inscripciones.filter(activa=True).count()


class Horario(models.Model):
    DIA_CHOICES = [
        (0, 'Lunes'),
        (1, 'Martes'),
        (2, 'Miércoles'),
        (3, 'Jueves'),
        (4, 'Viernes'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]
    
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.CASCADE,
        related_name='horarios'
    )
    dia_semana = models.IntegerField(choices=DIA_CHOICES)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    lugar = models.CharField(max_length=100, blank=True)
    
    class Meta:
        ordering = ['dia_semana', 'hora_inicio']
        verbose_name = 'Horario'
        verbose_name_plural = 'Horarios'
    
    def __str__(self):
        dias = dict(self.DIA_CHOICES)
        return f"{dias[self.dia_semana]} {self.hora_inicio}-{self.hora_fin}"


class Inscripcion(models.Model):
    socio = models.ForeignKey(
        'accounts.Socio',
        on_delete=models.CASCADE,
        related_name='inscripciones'
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.CASCADE,
        related_name='inscripciones'
    )
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    activa = models.BooleanField(default=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['socio', 'actividad']
        ordering = ['-fecha_inscripcion']
        verbose_name = 'Inscripción'
        verbose_name_plural = 'Inscripciones'
    
    def __str__(self):
        return f"{self.socio} - {self.actividad}"
