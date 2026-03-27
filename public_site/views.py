from django.views.generic import TemplateView
from .models import Banner, ConfiguracionClub
from activities.models import Actividad


class HomeView(TemplateView):
    template_name = 'public_site/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['banners'] = Banner.objects.filter(activo=True)[:5]
        context['actividades'] = Actividad.objects.filter(activa=True)[:6]
        context['config'] = ConfiguracionClub.get_config()
        return context
