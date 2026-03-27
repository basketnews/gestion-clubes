# Despliegue en AWS

Esta guia ya esta alineada con la estructura real del proyecto.

## Estado actual

- Desarrollo local: `config.settings.dev`
- Produccion: `config.settings.prod`
- Base comun: `config.settings.base`
- Base de datos por defecto: SQLite en desarrollo
- Produccion opcional con `DATABASE_URL` y PostgreSQL
- S3 opcional con `DJANGO_USE_S3=True`

No hace falta que tengas credenciales reales de AWS para trabajar localmente.

## Variables de entorno minimas para produccion

```env
DJANGO_SETTINGS_MODULE=config.settings.prod
DJANGO_SECRET_KEY=tu-secret-key-segura
DJANGO_ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com

# Base de datos
DATABASE_URL=postgres://usuario:password@host:5432/gestion_clubes
DATABASE_SSL_REQUIRE=True

# Email SMTP
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DJANGO_EMAIL_HOST=email-smtp.us-east-1.amazonaws.com
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_HOST_USER=tu-usuario-smtp
DJANGO_EMAIL_HOST_PASSWORD=tu-password-smtp
DJANGO_EMAIL_USE_TLS=True
DJANGO_DEFAULT_FROM_EMAIL=noreply@tu-dominio.com

# Seguridad
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SECURE_HSTS_SECONDS=31536000
DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=True
DJANGO_SECURE_HSTS_PRELOAD=True

# S3 opcional
DJANGO_USE_S3=False
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=us-east-1
```

## Dependencias de produccion

Ya estan declaradas en `requirements.txt`:

- `gunicorn`
- `psycopg2-binary`
- `dj-database-url`
- `whitenoise`
- `boto3`
- `django-storages`

## Opcion 1: EC2 simple con Nginx + Gunicorn

### 1. Preparar servidor

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip nginx
sudo mkdir -p /var/www/gestion-clubes
sudo chown -R $USER:$USER /var/www/gestion-clubes
```

### 2. Subir proyecto

```bash
git clone <tu-repo> /var/www/gestion-clubes
cd /var/www/gestion-clubes
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Exportar variables de entorno

Podrias hacerlo con un archivo `.env` cargado por systemd o con `Environment=` en el service.

Variables obligatorias:

- `DJANGO_SETTINGS_MODULE=config.settings.prod`
- `DJANGO_SECRET_KEY`
- `DJANGO_ALLOWED_HOSTS`

### 4. Migraciones y static files

```bash
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
```

### 5. Gunicorn

Archivo `/etc/systemd/system/gunicorn.service`:

```ini
[Unit]
Description=Gunicorn for gestion-clubes
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/gestion-clubes
Environment=DJANGO_SETTINGS_MODULE=config.settings.prod
Environment=DJANGO_SECRET_KEY=CAMBIAR
Environment=DJANGO_ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
ExecStart=/var/www/gestion-clubes/venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3

[Install]
WantedBy=multi-user.target
```

### 6. Nginx

Archivo `/etc/nginx/sites-available/gestion-clubes`:

```nginx
server {
    listen 80;
    server_name tu-dominio.com www.tu-dominio.com;

    client_max_body_size 20M;

    location /static/ {
        alias /var/www/gestion-clubes/staticfiles/;
    }

    location /media/ {
        alias /var/www/gestion-clubes/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 7. Activar servicios

```bash
sudo ln -s /etc/nginx/sites-available/gestion-clubes /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl enable gunicorn
sudo systemctl start gunicorn
sudo systemctl restart nginx
```

## Opcion 2: S3 para media

Si queres mover media a S3:

1. Instala dependencias con `pip install -r requirements.txt`
2. Configura:
   - `DJANGO_USE_S3=True`
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_STORAGE_BUCKET_NAME`
   - `AWS_S3_REGION_NAME`
3. Reinicia Gunicorn

Si `DJANGO_USE_S3=False`, el proyecto sigue usando `MEDIA_ROOT` local.

## Checklist previo al deploy

- `DJANGO_SETTINGS_MODULE=config.settings.prod`
- `DJANGO_SECRET_KEY` distinta a la de desarrollo
- `DJANGO_ALLOWED_HOSTS` configurado
- `DATABASE_URL` configurada si no queres SQLite
- `python manage.py migrate` ejecutado
- `python manage.py collectstatic --noinput` ejecutado
- email SMTP configurado si queres password reset real

## Validacion rapida

```bash
python manage.py check --deploy
python manage.py test
```

## Limitaciones actuales

- El proyecto no trae pipeline CI/CD todavia.
- S3 esta soportado por configuracion, pero es opcional.
- La guia no asume ECS/Fargate porque hoy el proyecto no trae artefactos Docker oficiales.
