from django.contrib import admin
from .models import Comunicacion, ComunicacionDestino


class ComunicacionDestinoInline(admin.TabularInline):
    model = ComunicacionDestino
    extra = 0
    readonly_fields = ('socio', 'leida', 'fecha_lectura')
    can_delete = False


@admin.register(Comunicacion)
class ComunicacionAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'tipo_destino', 'fecha_envio', 'destinatarios_count')
    list_filter = ('tipo_destino',)
    search_fields = ('titulo', 'contenido')
    readonly_fields = ('fecha_envio',)
    inlines = [ComunicacionDestinoInline]
    ordering = ['-fecha_envio']
    
    fieldsets = (
        (None, {
            'fields': ('titulo', 'contenido')
        }),
        ('Destinatarios', {
            'fields': ('tipo_destino',)
        }),
        ('Estado', {
            'fields': ('fecha_envio',),
            'classes': ('collapse',)
        }),
    )
    
    def destinatarios_count(self, obj):
        return obj.destinos.count()
    destinatarios_count.short_description = 'Destinatarios'


@admin.register(ComunicacionDestino)
class ComunicacionDestinoAdmin(admin.ModelAdmin):
    list_display = ('comunicacion', 'socio', 'leida', 'fecha_lectura')
    list_filter = ('leida', 'comunicacion')
    search_fields = ('socio__user__first_name', 'socio__user__last_name')
    readonly_fields = ('comunicacion', 'socio', 'leida', 'fecha_lectura')
