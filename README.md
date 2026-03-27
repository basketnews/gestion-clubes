# Gestion de Clubes

MVP en Django para administrar socios, cuotas, comunicaciones, actividades, profesores y un panel interno para administracion.

## Modulos principales

- `accounts`: registro, login, panel del socio, perfil, cuota y comunicaciones
- `admin_panel`: dashboard administrativo, socios, cuotas y comunicaciones
- `payments`: dominio de cuotas y servicios asociados
- `communications`: dominio de comunicaciones y servicios asociados
- `activities`: actividades, detalle y solicitud de clase de prueba
- `teachers`: listado y detalle de profesores
- `public_site`: home publica y configuracion del club

## Arquitectura actual

- El flujo del socio esta consolidado bajo `accounts`
- `payments` y `communications` se usan principalmente como apps de dominio/servicios
- Las vistas historicas de `payments` y `communications` quedaron reducidas a wrappers y ya no dependen de templates propios
- El panel admin delega reglas de negocio a servicios en vez de duplicarlas inline
- Settings separados por entorno:
  - `config.settings.base`
  - `config.settings.dev`
  - `config.settings.prod`

## Requisitos

- Python 3.12
- virtualenv recomendado

## Instalacion local

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Por defecto el proyecto usa `config.settings.dev` y SQLite.

## Variables de entorno utiles

Desarrollo local normalmente no necesita nada extra, pero podes definir:

```env
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=tu-clave-local-opcional
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

Para produccion, ver `docs/DEPLOY_AWS.md`.

Tenes un ejemplo listo en `.env.example`.

## Tests

```bash
venv/bin/pytest tests/test_views.py tests/test_models.py tests/test_services.py
```

## Flujos importantes

- Registro de socio con estado inicial `PENDIENTE`
- Activacion y gestion desde admin
- Generacion mensual de cuotas desde el panel admin
- Password reset por email
- Comunicaciones generales e individuales
- Solicitud de clase de prueba con notificacion a staff

## Estado del proyecto

Lo que ya esta bastante consolidado:

- cuotas y periodo mostrado correctamente
- password reset funcional
- acciones mutantes sensibles por POST
- panel admin reutilizando servicios
- proteccion para usuarios autenticados sin perfil `Socio`

Pendientes razonables para la siguiente etapa:

- separar mejor configuracion de produccion real por infraestructura
- documentar templates/rutas internas que ya no forman parte del flujo principal
- agregar mas cobertura de permisos y edge cases
