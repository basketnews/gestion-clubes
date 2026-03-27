from django.urls import path, reverse_lazy
from django.contrib.auth.views import LogoutView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(
        template_name='registration/logged_out.html',
        next_page='/'
    ), name='logout'),
    path('registro/', views.RegistroView.as_view(), name='register'),
    path('mi-panel/', views.DashboardView.as_view(), name='dashboard'),
    path('mi-panel/perfil/', views.PerfilView.as_view(), name='perfil'),
    path('mi-panel/cuota/', views.CuotaView.as_view(), name='cuota'),
    path('mi-panel/comunicaciones/', views.ComunicacionesView.as_view(), name='comunicaciones'),
    path('mi-panel/comunicaciones/<int:pk>/', views.ComunicacionDetailView.as_view(), name='comunicacion_detail'),
    # Password reset
    path('password-reset/', PasswordResetView.as_view(
        template_name='account/password_reset.html',
        email_template_name='account/password_reset_email.html',
        subject_template_name='account/password_reset_subject.txt',
        success_url=reverse_lazy('accounts:password_reset_done')
    ), name='password_reset'),
    path('password-reset/done/', PasswordResetDoneView.as_view(
        template_name='account/password_reset_done.html'
    ), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', PasswordResetConfirmView.as_view(
        template_name='account/password_reset_confirm.html',
        success_url=reverse_lazy('accounts:password_reset_complete')
    ), name='password_reset_confirm'),
    path('password-reset-complete/', PasswordResetCompleteView.as_view(
        template_name='account/password_reset_complete.html'
    ), name='password_reset_complete'),
]
