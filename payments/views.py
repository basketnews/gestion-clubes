from django.views.generic import RedirectView
from django.contrib.auth.mixins import LoginRequiredMixin


class MiCuotaView(LoginRequiredMixin, RedirectView):
    pattern_name = 'accounts:cuota'
    permanent = False


class HistorialCuotasView(LoginRequiredMixin, RedirectView):
    pattern_name = 'accounts:cuota'
    permanent = False
