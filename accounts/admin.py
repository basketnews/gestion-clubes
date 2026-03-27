from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Socio


class SocioInline(admin.StackedInline):
    model = Socio
    can_delete = False
    verbose_name_plural = 'Datos del Socio'
    fk_name = 'user'


class UserAdmin(BaseUserAdmin):
    inlines = (SocioInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_estado')
    list_filter = ('is_staff', 'is_active')
    
    def get_estado(self, obj):
        return obj.socio.estado if hasattr(obj, 'socio') else '-'
    get_estado.short_description = 'Estado'
    get_estado.admin_order_field = 'socio__estado'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Socio)
class SocioAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'documento', 'estado', 'fecha_alta', 'telefono')
    list_filter = ('estado', 'fecha_alta')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'documento')
    ordering = ['-fecha_alta']
    readonly_fields = ('fecha_alta',)
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('Usuario', {
            'fields': ('user',)
        }),
        ('Datos Personales', {
            'fields': ('telefono', 'fecha_nacimiento', 'documento')
        }),
        ('Estado', {
            'fields': ('estado', 'fecha_alta', 'fecha_baja')
        }),
    )
    
    actions = ['activar_socios', 'desactivar_socios']
    
    def activar_socios(self, request, queryset):
        for socio in queryset:
            socio.activar()
        self.message_user(request, f"{queryset.count()} socio(s) activado(s).")
    activar_socios.short_description = 'Activar socios seleccionados'
    
    def desactivar_socios(self, request, queryset):
        for socio in queryset:
            socio.desactivar()
        self.message_user(request, f"{queryset.count()} socio(s) desactivado(s).")
    desactivar_socios.short_description = 'Desactivar socios seleccionados'
