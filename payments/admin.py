from django.contrib import admin
from django.utils.html import format_html
from .models import Cuota


@admin.register(Cuota)
class CuotaAdmin(admin.ModelAdmin):
    list_display = ('socio', 'mes', 'anio', 'monto', 'estado_display', 'fecha_vencimiento', 'fecha_pago')
    list_filter = ('estado', 'anio', 'mes')
    search_fields = ('socio__user__first_name', 'socio__user__last_name', 'socio__documento')
    date_hierarchy = 'fecha_vencimiento'
    raw_id_fields = ('socio',)
    readonly_fields = ('fecha_pago',)
    ordering = ['-anio', '-mes']
    list_per_page = 50
    
    actions = ['marcar_como_pagada', 'marcar_como_vencida']
    
    def estado_display(self, obj):
        colors = {
            'PENDIENTE': '#f0ad4e',
            'PAGADA': '#5cb85c',
            'VENCIDA': '#d9534f'
        }
        return format_html(
            '<span style="color: white; background: {}; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.estado, '#777'),
            obj.get_estado_display()
        )
    estado_display.short_description = 'Estado'
    
    @admin.action(description='Marcar como pagada')
    def marcar_como_pagada(self, request, queryset):
        for cuota in queryset:
            cuota.marcar_pagada()
        self.message_user(request, f"{queryset.count()} cuota(s) marcada(s) como pagada.")
    
    @admin.action(description='Marcar como vencida')
    def marcar_como_vencida(self, request, queryset):
        for cuota in queryset:
            cuota.marcar_vencida()
        self.message_user(request, f"{queryset.count()} cuota(s) marcada(s) como vencida.")
