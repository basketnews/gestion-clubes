from django.views.generic import RedirectView
from django.contrib.auth.mixins import LoginRequiredMixin


class MisComunicacionesView(LoginRequiredMixin, RedirectView):
    pattern_name = 'accounts:comunicaciones'
    permanent = False
