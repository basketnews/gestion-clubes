from django.db import models


class Banner(models.Model):
    titulo = models.CharField(max_length=200, blank=True)
    subtitulo = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='banners/')
    texto_boton = models.CharField(max_length=50, default='Ver más')
    url_boton = models.CharField(max_length=200, blank=True)
    orden = models.IntegerField(default=0)
    activo = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['orden']
        verbose_name = 'Banner'
        verbose_name_plural = 'Banners'
    
    def __str__(self):
        return self.titulo or f"Banner {self.orden}"


class ConfiguracionClub(models.Model):
    logo = models.ImageField(upload_to='config/', blank=True, null=True)
    nombre_club = models.CharField(max_length=200, default='Club Deportivo')
    precio_cuota_mensual = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Precio por defecto para nuevas cuotas'
    )
    telefono = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=300, blank=True)
    
    class Meta:
        verbose_name = 'Configuración del Club'
        verbose_name_plural = 'Configuraciones del Club'
    
    def __str__(self):
        return "Configuración del Club"
    
    def save(self, *args, **kwargs):
        if not self.pk and ConfiguracionClub.objects.exists():
            # Si ya existe una configuración, actualizarla en lugar de crear otra
            self.pk = ConfiguracionClub.objects.first().pk
        super().save(*args, **kwargs)
    
    @classmethod
    def get_config(cls):
        config, _ = cls.objects.get_or_create(pk=1)
        return config
