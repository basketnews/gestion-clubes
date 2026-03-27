from django.views.generic import TemplateView

from activities.models import Actividad

from .models import Banner


class HomeView(TemplateView):
    template_name = "public_site/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["banners"] = Banner.objects.filter(activo=True)[:5]
        context["actividades"] = Actividad.objects.filter(activa=True)[:6]
        return context
