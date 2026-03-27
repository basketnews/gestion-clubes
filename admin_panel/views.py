from django.contrib import admin
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from django.views.decorators.http import require_POST


def is_admin(user):
    return user.is_staff


@user_passes_test(is_admin)
def dashboard(request):
    from accounts.models import Socio
    from payments.models import Cuota
    from activities.models import Actividad
    from communications.models import Comunicacion
    
    hoy = timezone.now().date()
    mes_actual = hoy.month
    anio_actual = hoy.year
    
    # Socios
    total_socios = Socio.objects.count()
    socios_activos = Socio.objects.activos().count()
    
    # Cuotas vencidas
    vencidas = Cuota.objects.filter(
        estado__in=['PENDIENTE', 'VENCIDA'],
        fecha_vencimiento__lt=hoy
    ).count()
    
    # Ingresos del mes
    ingresos_mes = Cuota.objects.filter(
        estado='PAGADA',
        mes=mes_actual,
        anio=anio_actual
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    # Total actividades
    total_actividades = Actividad.objects.filter(activa=True).count()
    
    # Comunicaciones del mes
    comunicaciones_mes = Comunicacion.objects.filter(
        fecha_envio__month=mes_actual,
        fecha_envio__year=anio_actual
    ).count()
    
    return render(request, 'admin_panel/dashboard.html', {
        'total_socios': total_socios,
        'socios_activos': socios_activos,
        'vencidas': vencidas,
        'ingresos_mes': ingresos_mes,
        'total_actividades': total_actividades,
        'comunicaciones_mes': comunicaciones_mes,
    })


@user_passes_test(is_admin)
def socios_list(request):
    from accounts.models import Socio
    query = request.GET.get('q', '')
    estado = request.GET.get('estado', '')
    
    socios = Socio.objects.select_related('user')
    
    if query:
        from django.db.models import Q
        socios = socios.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__email__icontains=query) |
            Q(documento__icontains=query)
        )
    
    if estado:
        socios = socios.filter(estado=estado)
    
    return render(request, 'admin_panel/socios_list.html', {'socios': socios})


@user_passes_test(is_admin)
def socio_detail(request, pk):
    from accounts.models import Socio
    from payments.models import Cuota
    from activities.models import Inscripcion
    
    socio = get_object_or_404(Socio, pk=pk)
    cuotas = Cuota.objects.filter(socio=socio).order_by('-anio', '-mes')[:10]
    inscripciones = Inscripcion.objects.filter(socio=socio, activa=True).select_related('actividad')
    
    return render(request, 'admin_panel/socio_detail.html', {
        'socio': socio,
        'cuotas': cuotas,
        'inscripciones': inscripciones,
    })


@user_passes_test(is_admin)
def socio_create(request):
    from django.contrib.auth.models import User
    from accounts.models import Socio
    from django.contrib.auth.forms import UserCreationForm
    from django import forms
    from crispy_forms.helper import FormHelper
    
    class UserForm(UserCreationForm):
        first_name = forms.CharField(max_length=150, required=True, label='Nombre')
        last_name = forms.CharField(max_length=150, required=True, label='Apellido')
        email = forms.EmailField(required=True)
        
        class Meta:
            model = User
            fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    class SocioForm(forms.ModelForm):
        class Meta:
            model = Socio
            fields = ('documento', 'telefono', 'fecha_nacimiento', 'estado')
        
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.helper = FormHelper()
            self.helper.form_tag = False
    
    if request.method == 'POST':
        user_form = UserForm(request.POST)
        socio_form = SocioForm(request.POST)
        if user_form.is_valid() and socio_form.is_valid():
            user = user_form.save(commit=False)
            user.email = user_form.cleaned_data['email']
            user.first_name = user_form.cleaned_data['first_name']
            user.last_name = user_form.cleaned_data['last_name']
            user.save()
            
            socio = socio_form.save(commit=False)
            socio.user = user
            socio.save()
            
            messages.success(request, f'Socio {user.get_full_name()} creado exitosamente.')
            return redirect('admin_panel:socio_detail', pk=socio.pk)
    else:
        user_form = UserForm()
        socio_form = SocioForm(initial={'estado': 'ACTIVO'})
    
    return render(request, 'admin_panel/socio_form.html', {
        'user_form': user_form,
        'socio_form': socio_form,
        'titulo': 'Nuevo Socio'
    })


@user_passes_test(is_admin)
def socio_update(request, pk):
    from django.contrib.auth.models import User
    from accounts.models import Socio
    from django import forms
    from crispy_forms.helper import FormHelper
    from crispy_forms.layout import Layout, Submit, HTML
    
    socio = get_object_or_404(Socio, pk=pk)
    
    class SocioForm(forms.ModelForm):
        class Meta:
            model = Socio
            fields = ('telefono', 'fecha_nacimiento', 'estado')
        
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.helper = FormHelper()
            self.helper.form_tag = False
    
    class UserForm(forms.ModelForm):
        first_name = forms.CharField(max_length=150, required=True, label='Nombre')
        last_name = forms.CharField(max_length=150, required=True, label='Apellido')
        email = forms.EmailField(required=True)
        
        class Meta:
            model = User
            fields = ('first_name', 'last_name', 'email')
    
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=socio.user)
        socio_form = SocioForm(request.POST, instance=socio)
        if user_form.is_valid() and socio_form.is_valid():
            user = user_form.save()
            socio_form.save()
            messages.success(request, 'Socio actualizado.')
            return redirect('admin_panel:socio_detail', pk=pk)
    else:
        user_form = UserForm(instance=socio.user)
        socio_form = SocioForm(instance=socio)
    
    return render(request, 'admin_panel/socio_edit.html', {
        'user_form': user_form,
        'socio_form': socio_form,
        'socio': socio
    })


@user_passes_test(is_admin)
def cuotas_list(request):
    from payments.models import Cuota
    from django.db.models import Q
    
    query = request.GET.get('q', '')
    estado = request.GET.get('estado', '')
    
    cuotas = Cuota.objects.select_related('socio__user').order_by('-anio', '-mes')
    
    if query:
        cuotas = cuotas.filter(
            Q(socio__user__first_name__icontains=query) |
            Q(socio__user__last_name__icontains=query) |
            Q(socio__documento__icontains=query)
        )
    
    if estado:
        cuotas = cuotas.filter(estado=estado)
    
    # Para el formulario de generación
    from datetime import datetime
    current_month = datetime.now().month
    current_year = datetime.now().year
    months = range(1, 13)
    years = range(current_year - 2, current_year + 1)
    
    return render(request, 'admin_panel/cuotas_list.html', {
        'cuotas': cuotas,
        'months': months,
        'current_month': current_month,
        'current_year': current_year,
        'years': years
    })


@user_passes_test(is_admin)
def generar_cuotas_mes(request):
    from payments.services import CuotaService
    
    if request.method == 'POST':
        mes = int(request.POST.get('mes'))
        anio = int(request.POST.get('anio'))

        try:
            resultado = CuotaService.generar_cuotas_mes(mes, anio)
        except ValueError:
            messages.error(request, 'No hay un precio de cuota definido en la configuración del club.')
            return redirect('admin_panel:cuotas_list')

        creadas = resultado['creadas']
        ya_existen = resultado['ya_existen']
        if ya_existen:
            messages.success(request, f'Se generaron {creadas} cuotas para {mes}/{anio}. {ya_existen} ya existian.')
        else:
            messages.success(request, f'Se generaron {creadas} cuotas para {mes}/{anio}.')
        return redirect('admin_panel:cuotas_list')
    
    return redirect('admin_panel:cuotas_list')


@require_POST
@user_passes_test(is_admin)
def marcar_cuota_pagada(request, pk):
    from payments.services import CuotaService

    cuota = CuotaService.registrar_pago(pk)
    messages.success(request, f'Cuota de {cuota.socio} marcada como pagada.')
    return redirect('admin_panel:cuotas_list')


@user_passes_test(is_admin)
def comunicaciones_list(request):
    from communications.models import Comunicacion
    comunicaciones = Comunicacion.objects.all().order_by('-fecha_envio')
    return render(request, 'admin_panel/comunicaciones_list.html', {'comunicaciones': comunicaciones})


@user_passes_test(is_admin)
def comunicacion_create(request):
    from communications.services import ComunicacionService
    from accounts.models import Socio
    
    if request.method == 'POST':
        titulo = (request.POST.get('titulo') or '').strip()
        contenido = (request.POST.get('contenido') or '').strip()
        tipo = request.POST.get('tipo_destino')
        socio_id = request.POST.get('socio_id')

        if not titulo or not contenido:
            messages.error(request, 'Titulo y contenido son obligatorios.')
            return redirect('admin_panel:comunicacion_create')

        if tipo == 'GENERAL':
            comunicacion = ComunicacionService.enviar_general(titulo, contenido)
            total = comunicacion.destinos.count()
            messages.success(request, f'Comunicacion enviada a {total} socios.')
        else:
            if not socio_id:
                messages.error(request, 'Tenes que seleccionar un socio para el envio individual.')
                return redirect('admin_panel:comunicacion_create')

            socio = get_object_or_404(Socio, pk=socio_id)
            ComunicacionService.enviar_individual(socio.pk, titulo, contenido)
            messages.success(request, f'Comunicacion enviada a {socio.nombre_completo}.')
        
        return redirect('admin_panel:comunicaciones_list')
    
    socios = Socio.objects.activos().select_related('user')
    return render(request, 'admin_panel/comunicacion_form.html', {'socios': socios})
