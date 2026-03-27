from django.db import models


class Profesor(models.Model):
    nombre = models.CharField(max_length=200)
    disciplina = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    foto = models.ImageField(upload_to='profesores/', blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['nombre']
        verbose_name = 'Profesor'
        verbose_name_plural = 'Profesores'
    
    def __str__(self):
        return f"{self.nombre} - {self.disciplina}"
