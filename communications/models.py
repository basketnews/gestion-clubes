from django.db import models


class Comunicacion(models.Model):
    TIPO_DESTINO_CHOICES = [
        ('INDIVIDUAL', 'Individual'),
        ('GENERAL', 'General - Todos los socios'),
    ]
    
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    tipo_destino = models.CharField(
        max_length=20,
        choices=TIPO_DESTINO_CHOICES,
        default='GENERAL'
    )
    fecha_envio = models.DateTimeField(auto_now_add=True)
    enviado = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-fecha_envio']
        verbose_name = 'Comunicación'
        verbose_name_plural = 'Comunicaciones'
    
    def __str__(self):
        return self.titulo


class ComunicacionDestino(models.Model):
    comunicacion = models.ForeignKey(
        Comunicacion,
        on_delete=models.CASCADE,
        related_name='destinos'
    )
    socio = models.ForeignKey(
        'accounts.Socio',
        on_delete=models.CASCADE,
        related_name='comunicaciones_recibidas'
    )
    leida = models.BooleanField(default=False)
    fecha_lectura = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['comunicacion', 'socio']
        verbose_name = 'Destinatario de Comunicación'
        verbose_name_plural = 'Destinatarios de Comunicaciones'
    
    def __str__(self):
        return f"{self.comunicacion.titulo} -> {self.socio}"
    
    def marcar_leida(self):
        from django.utils import timezone
        self.leida = True
        self.fecha_lectura = timezone.now()
        self.save()
