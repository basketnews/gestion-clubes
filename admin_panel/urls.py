from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('socios/', views.socios_list, name='socios_list'),
    path('socios/nuevo/', views.socio_create, name='socio_create'),
    path('socios/<int:pk>/', views.socio_detail, name='socio_detail'),
    path('socios/<int:pk>/editar/', views.socio_update, name='socio_update'),
    path('cuotas/', views.cuotas_list, name='cuotas_list'),
    path('cuotas/generar/', views.generar_cuotas_mes, name='generar_cuotas'),
    path('cuotas/<int:pk>/pagar/', views.marcar_cuota_pagada, name='cuota_pagar'),
    path('comunicaciones/', views.comunicaciones_list, name='comunicaciones_list'),
    path('comunicaciones/nueva/', views.comunicacion_create, name='comunicacion_create'),
]
