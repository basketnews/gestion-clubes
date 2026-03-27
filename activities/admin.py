from django.contrib import admin
from .models import Actividad, Horario, Inscripcion


class HorarioInline(admin.TabularInline):
    model = Horario
    extra = 1
    ordering = ['dia_semana', 'hora_inicio']


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'profesor', 'precio', 'frecuencia_pago', 'activa')
    list_filter = ('activa', 'frecuencia_pago', 'profesor')
    search_fields = ('nombre', 'descripcion')
    list_editable = ('activa',)
    list_per_page = 50
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': ('nombre', 'descripcion', 'imagen')
        }),
        ('Precio y Frecuencia', {
            'fields': ('precio', 'frecuencia_pago')
        }),
        ('Información', {
            'fields': ('profesor', 'activa')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = ('actividad', 'dia_semana', 'hora_inicio', 'hora_fin', 'lugar')
    list_filter = ('actividad', 'dia_semana')
    search_fields = ('actividad__nombre', 'lugar')
    ordering = ['actividad', 'dia_semana', 'hora_inicio']


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ('socio', 'actividad', 'fecha_inscripcion', 'activa')
    list_filter = ('actividad', 'activa')
    search_fields = ('socio__user__first_name', 'socio__user__last_name', 'actividad__nombre')
    list_editable = ('activa',)
    raw_id_fields = ('socio',)
    readonly_fields = ('fecha_inscripcion',)
    ordering = ['-fecha_inscripcion']
    
    actions = ['activar_inscripciones', 'desactivar_inscripciones']
    
    @admin.action(description='Activar inscripciones seleccionadas')
    def activar_inscripciones(self, request, queryset):
        queryset.update(activa=True)
        self.message_user(request, f"{queryset.count()} inscripción(es) activada(s).")
    
    @admin.action(description='Desactivar inscripciones seleccionadas')
    def desactivar_inscripciones(self, request, queryset):
        queryset.update(activa=False)
        self.message_user(request, f"{queryset.count()} inscripción(es) desactivada(s).")
