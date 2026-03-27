from django.urls import path
from . import views

app_name = 'activities'

urlpatterns = [
    path('', views.ActividadesListView.as_view(), name='list'),
    path('<int:pk>/', views.ActividadDetailView.as_view(), name='detail'),
    path('<int:pk>/solicitar/', views.solicitar_clase_prueba, name='solicitar'),
]
