from django.contrib import admin
from .models import Profesor


@admin.register(Profesor)
class ProfesorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'disciplina', 'activo')
    list_filter = ('disciplina', 'activo')
    search_fields = ('nombre', 'disciplina')
    list_editable = ('activo',)
    ordering = ['nombre']
    
    fieldsets = (
        (None, {
            'fields': ('nombre', 'disciplina', 'foto')
        }),
        ('Biografía', {
            'fields': ('bio',)
        }),
        ('Estado', {
            'fields': ('activo',)
        }),
    )
