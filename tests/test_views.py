import pytest
from datetime import date

from django.contrib.auth.models import User
from django.core import mail
from django.urls import reverse

from accounts.models import Socio
from activities.models import Actividad
from communications.models import Comunicacion, ComunicacionDestino
from public_site.models import ConfiguracionClub
from payments.models import Cuota


@pytest.fixture
def socio_user(db):
    user = User.objects.create_user(
        username='socio',
        email='socio@test.com',
        password='testpass123',
        first_name='Sofi',
        last_name='Perez',
    )
    socio = Socio.objects.create(
        user=user,
        documento='12345678',
        estado='ACTIVO',
        telefono='1122334455',
    )
    return user, socio


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username='admin',
        email='admin@test.com',
        password='testpass123',
        is_staff=True,
        first_name='Admin',
        last_name='User',
    )


@pytest.fixture
def plain_user(db):
    return User.objects.create_user(
        username='plain',
        email='plain@test.com',
        password='testpass123',
        first_name='Plain',
        last_name='User',
    )


@pytest.fixture
def staff_with_socio(staff_user):
    socio = Socio.objects.create(
        user=staff_user,
        documento='87654321',
        estado='ACTIVO',
    )
    return staff_user, socio


@pytest.fixture
def actividad(db):
    return Actividad.objects.create(
        nombre='Natacion',
        descripcion='Clase de prueba',
        precio=5000,
        frecuencia_pago='MENSUAL',
        activa=True,
    )


@pytest.mark.django_db
def test_cuota_nombre_mes_y_periodo(socio_user):
    _, socio = socio_user
    cuota = Cuota.objects.create(
        socio=socio,
        mes=3,
        anio=2026,
        monto=5000,
        fecha_vencimiento=date(2026, 4, 10),
    )

    assert cuota.nombre_mes == 'Marzo'
    assert cuota.periodo == 'Marzo 2026'


@pytest.mark.django_db
def test_cuota_view_renderiza_periodo(client, socio_user):
    user, socio = socio_user
    client.force_login(user)
    Cuota.objects.create(
        socio=socio,
        mes=3,
        anio=2026,
        monto=5000,
        fecha_vencimiento=date(2026, 4, 10),
    )

    response = client.get(reverse('accounts:cuota'))

    assert response.status_code == 200
    assert 'Marzo 2026' in response.content.decode()


@pytest.mark.django_db
def test_login_get_preserva_next(client):
    target = reverse('accounts:cuota')

    response = client.get(reverse('accounts:login'), {'next': target})

    assert response.status_code == 200
    assert f'value="{target}"' in response.content.decode()


@pytest.mark.django_db
def test_login_post_redirige_a_next_seguro(client, socio_user):
    user, _ = socio_user
    target = reverse('accounts:cuota')

    response = client.post(reverse('accounts:login'), {
        'username': user.username,
        'password': 'testpass123',
        'next': target,
    })

    assert response.status_code == 302
    assert response.url == target


@pytest.mark.django_db
def test_login_ignora_next_inseguro(client, socio_user):
    user, _ = socio_user

    response = client.post(reverse('accounts:login'), {
        'username': user.username,
        'password': 'testpass123',
        'next': 'https://evil.example.com/',
    })

    assert response.status_code == 302
    assert response.url == reverse('accounts:dashboard')


@pytest.mark.django_db
def test_dashboard_redirige_si_usuario_no_tiene_socio(client, plain_user):
    client.force_login(plain_user)

    response = client.get(reverse('accounts:dashboard'), follow=True)

    assert response.redirect_chain[-1][0] == reverse('public_site:home')
    messages = [message.message for message in response.context['messages']]
    assert any('perfil de socio' in message for message in messages)


@pytest.mark.django_db
def test_cuota_redirige_si_usuario_no_tiene_socio(client, plain_user):
    client.force_login(plain_user)

    response = client.get(reverse('accounts:cuota'), follow=True)

    assert response.redirect_chain[-1][0] == reverse('public_site:home')


@pytest.mark.django_db
def test_password_reset_envia_email(client, settings):
    settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
    User.objects.create_user(
        username='resetuser',
        email='reset@test.com',
        password='testpass123',
    )

    response = client.post(reverse('accounts:password_reset'), {
        'email': 'reset@test.com',
    })

    assert response.status_code == 302
    assert response.url == reverse('accounts:password_reset_done')
    assert len(mail.outbox) == 1
    assert 'Restablecer tu contrasena' not in mail.outbox[0].subject
    assert 'Restablecer tu contraseña' in mail.outbox[0].subject
    assert 'password-reset-confirm' in mail.outbox[0].body


@pytest.mark.django_db
def test_admin_cuotas_list_muestra_12_meses(client, staff_user):
    client.force_login(staff_user)

    response = client.get(reverse('admin_panel:cuotas_list'))
    content = response.content.decode()

    assert response.status_code == 200
    for month in range(1, 13):
        assert f'value="{month}"' in content


@pytest.mark.django_db
def test_admin_generar_cuotas_usa_servicio(client, staff_user, socio_user):
    client.force_login(staff_user)
    config = ConfiguracionClub.get_config()
    config.precio_cuota_mensual = 5000
    config.save()

    response = client.post(reverse('admin_panel:generar_cuotas'), {
        'mes': 4,
        'anio': 2026,
    })

    assert response.status_code == 302
    assert Cuota.objects.filter(mes=4, anio=2026).count() == 1


@pytest.mark.django_db
def test_admin_generar_cuotas_informa_existentes(client, staff_user, socio_user):
    _, socio = socio_user
    client.force_login(staff_user)
    config = ConfiguracionClub.get_config()
    config.precio_cuota_mensual = 5000
    config.save()
    Cuota.objects.create(
        socio=socio,
        mes=5,
        anio=2026,
        monto=5000,
        fecha_vencimiento=date(2026, 6, 10),
    )

    response = client.post(reverse('admin_panel:generar_cuotas'), {
        'mes': 5,
        'anio': 2026,
    }, follow=True)

    messages = [message.message for message in response.context['messages']]
    assert any('ya existian' in message for message in messages)


@pytest.mark.django_db
def test_marcar_cuota_pagada_requiere_post(client, staff_user, socio_user):
    _, socio = socio_user
    cuota = Cuota.objects.create(
        socio=socio,
        mes=3,
        anio=2026,
        monto=5000,
        fecha_vencimiento=date(2026, 4, 10),
        estado='PENDIENTE',
    )
    client.force_login(staff_user)

    get_response = client.get(reverse('admin_panel:cuota_pagar', args=[cuota.pk]))
    cuota.refresh_from_db()

    assert get_response.status_code == 405
    assert cuota.estado == 'PENDIENTE'

    post_response = client.post(reverse('admin_panel:cuota_pagar', args=[cuota.pk]))
    cuota.refresh_from_db()

    assert post_response.status_code == 302
    assert cuota.estado == 'PAGADA'


@pytest.mark.django_db
def test_solicitar_clase_prueba_requiere_post(client, socio_user, actividad, staff_with_socio):
    user, _ = socio_user
    client.force_login(user)

    get_response = client.get(reverse('activities:solicitar', args=[actividad.pk]))

    assert get_response.status_code == 405
    assert Comunicacion.objects.count() == 0

    post_response = client.post(reverse('activities:solicitar', args=[actividad.pk]))

    assert post_response.status_code == 302
    assert Comunicacion.objects.count() == 1
    assert ComunicacionDestino.objects.count() == 1


@pytest.mark.django_db
def test_solicitar_clase_prueba_notifica_admin_sin_socio_por_email(client, socio_user, actividad, staff_user, settings):
    settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
    user, _ = socio_user
    client.force_login(user)

    response = client.post(reverse('activities:solicitar', args=[actividad.pk]))

    assert response.status_code == 302
    assert Comunicacion.objects.count() == 1
    assert ComunicacionDestino.objects.count() == 0
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [staff_user.email]


@pytest.mark.django_db
def test_admin_comunicacion_general_usa_servicio(client, staff_user, socio_user, settings):
    settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
    client.force_login(staff_user)

    response = client.post(reverse('admin_panel:comunicacion_create'), {
        'tipo_destino': 'GENERAL',
        'titulo': 'Aviso general',
        'contenido': 'Contenido para todos',
    })

    assert response.status_code == 302
    assert Comunicacion.objects.count() == 1
    assert ComunicacionDestino.objects.count() == 1
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_admin_comunicacion_individual_requiere_socio(client, staff_user):
    client.force_login(staff_user)

    response = client.post(reverse('admin_panel:comunicacion_create'), {
        'tipo_destino': 'INDIVIDUAL',
        'titulo': 'Aviso',
        'contenido': 'Contenido',
        'socio_id': '',
    }, follow=True)

    messages = [message.message for message in response.context['messages']]
    assert any('seleccionar un socio' in message for message in messages)
    assert Comunicacion.objects.count() == 0


@pytest.mark.django_db
def test_payments_views_redirigen_a_accounts(client, socio_user):
    user, _ = socio_user
    client.force_login(user)

    response = client.get('/payments/mi-cuota/')

    assert response.status_code == 404


@pytest.mark.django_db
def test_communications_views_siguen_sin_exponerse(client, socio_user):
    user, _ = socio_user
    client.force_login(user)

    response = client.get('/communications/')

    assert response.status_code == 404
