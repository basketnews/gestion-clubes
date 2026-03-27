from django.views.generic import ListView, DetailView
from .models import Profesor


class ProfesoresListView(ListView):
    model = Profesor
    template_name = 'teachers/lista.html'
    context_object_name = 'profesores'
    
    def get_queryset(self):
        return Profesor.objects.filter(activo=True)


class ProfesorDetailView(DetailView):
    model = Profesor
    template_name = 'teachers/detail.html'
    context_object_name = 'profesor'
    
    def get_queryset(self):
        return Profesor.objects.filter(activo=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['actividades'] = self.object.actividades.filter(activa=True)
        return context
