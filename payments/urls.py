from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('mi-cuota/', views.MiCuotaView.as_view(), name='mi_cuota'),
    path('mi-cuota/historial/', views.HistorialCuotasView.as_view(), name='historial'),
]
