from django.views.generic import ListView, DetailView
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.http import require_POST
from .models import Actividad


class ActividadesListView(ListView):
    model = Actividad
    template_name = 'activities/lista.html'
    context_object_name = 'actividades'
    
    def get_queryset(self):
        return Actividad.objects.filter(activa=True).select_related('profesor')


class ActividadDetailView(DetailView):
    model = Actividad
    template_name = 'activities/detail.html'
    context_object_name = 'actividad'
    
    def get_queryset(self):
        return Actividad.objects.filter(activa=True).select_related('profesor').prefetch_related('horarios')


@require_POST
def solicitar_clase_prueba(request, pk):
    actividad = get_object_or_404(Actividad, pk=pk, activa=True)
    
    if not request.user.is_authenticated:
        return redirect(f"{reverse('accounts:login')}?next={reverse('activities:detail', args=[pk])}")
    
    from accounts.models import Socio
    from communications.services import ComunicacionService
    
    try:
        socio = request.user.socio
    except Socio.DoesNotExist:
        messages.error(request, 'No tenés un perfil de socio registrado.')
        return redirect('activities:detail', pk=pk)
    
    ComunicacionService.notificar_admins(
        titulo=f'Clase de prueba solicitada: {actividad.nombre}',
        contenido=f'El socio {socio.nombre_completo} (DNI: {socio.documento}) '
                  f'solicita una clase de prueba de {actividad.nombre}.\n\n'
                  f'Email: {request.user.email}\n'
                  f'Telefono: {socio.telefono or "No proporcionado"}'
    )

    messages.success(request, '¡Solicitud enviada! Un administrador se comunicará con vos.')
    return redirect('activities:detail', pk=pk)
