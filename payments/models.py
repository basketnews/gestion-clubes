from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Cuota(models.Model):
    MESES = {
        1: 'Enero',
        2: 'Febrero',
        3: 'Marzo',
        4: 'Abril',
        5: 'Mayo',
        6: 'Junio',
        7: 'Julio',
        8: 'Agosto',
        9: 'Septiembre',
        10: 'Octubre',
        11: 'Noviembre',
        12: 'Diciembre',
    }

    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
        ('VENCIDA', 'Vencida'),
    ]
    
    socio = models.ForeignKey(
        'accounts.Socio',
        on_delete=models.CASCADE,
        related_name='cuotas'
    )
    mes = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    anio = models.IntegerField(validators=[MinValueValidator(2020)])
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    fecha_vencimiento = models.DateField()
    fecha_pago = models.DateTimeField(null=True, blank=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['socio', 'mes', 'anio']
        ordering = ['-anio', '-mes']
        verbose_name = 'Cuota'
        verbose_name_plural = 'Cuotas'
    
    def __str__(self):
        return f"{self.socio} - {self.nombre_mes} {self.anio}"

    @property
    def nombre_mes(self):
        return self.MESES.get(self.mes, str(self.mes))

    @property
    def periodo(self):
        return f"{self.nombre_mes} {self.anio}"
    
    @property
    def esta_vencida(self):
        if self.estado == 'PAGADA':
            return False
        return self.fecha_vencimiento < timezone.now().date()
    
    def marcar_pagada(self, observaciones=''):
        self.estado = 'PAGADA'
        self.fecha_pago = timezone.now()
        if observaciones:
            self.observaciones = observaciones
        self.save()
    
    def marcar_vencida(self):
        if self.estado == 'PENDIENTE':
            self.estado = 'VENCIDA'
            self.save()
