from django.urls import path
from . import views

app_name = 'teachers'

urlpatterns = [
    path('', views.ProfesoresListView.as_view(), name='list'),
    path('<int:pk>/', views.ProfesorDetailView.as_view(), name='detail'),
]
