from django.contrib import admin
from .models import Banner, ConfiguracionClub


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'orden', 'activo')
    list_editable = ('orden', 'activo')
    ordering = ['orden']
    
    fieldsets = (
        (None, {
            'fields': ('titulo', 'subtitulo', 'imagen')
        }),
        ('Botón', {
            'fields': ('texto_boton', 'url_boton')
        }),
        ('Visibilidad', {
            'fields': ('orden', 'activo')
        }),
    )


@admin.register(ConfiguracionClub)
class ConfiguracionClubAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Logo e Identidad', {
            'fields': ('logo', 'nombre_club')
        }),
        ('Precio de Cuota', {
            'fields': ('precio_cuota_mensual',),
            'description': 'Este precio se usará como valor por defecto al generar cuotas.'
        }),
        ('Contacto', {
            'fields': ('telefono', 'email', 'direccion')
        }),
    )
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_add_permission(self, request):
        return ConfiguracionClub.objects.count() == 0
