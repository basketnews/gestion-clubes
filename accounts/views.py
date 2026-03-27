from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin, AccessMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import CreateView, TemplateView, UpdateView, ListView, DetailView, View
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from .models import Socio
from .forms import RegistroForm, SocioUpdateForm


class CustomLoginView(View):
    """Login con redirect condicional según tipo de usuario."""
    
    template_name = 'account/login.html'

    def get_redirect_url(self, request):
        next_url = request.POST.get('next') or request.GET.get('next')
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return next_url
        return None

    def get_default_redirect(self, user):
        if user.is_staff:
            return reverse_lazy('admin_panel:dashboard')
        if hasattr(user, 'socio'):
            return reverse_lazy('accounts:dashboard')
        return '/'
    
    def get(self, request):
        return render(request, self.template_name, {'next': self.get_redirect_url(request)})
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)

            return redirect(self.get_redirect_url(request) or self.get_default_redirect(user))
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
            return render(request, self.template_name, {
                'username': username,
                'next': self.get_redirect_url(request),
            })


class RegistroView(CreateView):
    model = User
    form_class = RegistroForm
    template_name = 'account/registro.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, '¡Registro exitoso! Un administrador activará tu cuenta.')
        return response


class SocioRequiredMixin(LoginRequiredMixin, AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if not hasattr(request.user, 'socio'):
            messages.warning(request, 'Tu usuario no tiene un perfil de socio asociado.')
            return redirect('public_site:home')

        return super().dispatch(request, *args, **kwargs)


class DashboardView(SocioRequiredMixin, TemplateView):
    template_name = 'account/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        socio = self.request.user.socio
        context['socio'] = socio
        
        # Última cuota
        from payments.models import Cuota
        context['ultima_cuota'] = Cuota.objects.filter(
            socio=socio
        ).order_by('-anio', '-mes').first()
        
        # Comunicaciones no leídas
        from communications.models import ComunicacionDestino
        context['comunicaciones_no_leidas'] = ComunicacionDestino.objects.filter(
            socio=socio,
            leida=False
        ).count()
        
        return context


class PerfilView(SocioRequiredMixin, UpdateView):
    model = Socio
    form_class = SocioUpdateForm
    template_name = 'account/perfil.html'
    success_url = reverse_lazy('accounts:perfil')
    
    def get_object(self):
        return self.request.user.socio
    
    def form_valid(self, form):
        messages.success(self.request, '¡Datos actualizados!')
        return super().form_valid(form)


class CuotaView(SocioRequiredMixin, TemplateView):
    template_name = 'account/cuota.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        socio = self.request.user.socio
        from payments.models import Cuota
        context['cuotas'] = Cuota.objects.filter(socio=socio).order_by('-anio', '-mes')
        context['ultima_cuota'] = context['cuotas'].first()
        return context


class ComunicacionesView(SocioRequiredMixin, ListView):
    template_name = 'account/comunicaciones.html'
    context_object_name = 'comunicaciones'
    
    def get_queryset(self):
        socio = self.request.user.socio
        from communications.models import ComunicacionDestino
        return ComunicacionDestino.objects.filter(
            socio=socio
        ).select_related('comunicacion').order_by('-comunicacion__fecha_envio')


class ComunicacionDetailView(SocioRequiredMixin, DetailView):
    template_name = 'account/comunicacion_detail.html'
    context_object_name = 'destino'
    
    def get_queryset(self):
        socio = self.request.user.socio
        from communications.models import ComunicacionDestino
        return ComunicacionDestino.objects.filter(
            socio=socio
        ).select_related('comunicacion')
    
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        self.object.marcar_leida()
        return response
