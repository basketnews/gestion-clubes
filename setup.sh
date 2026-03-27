#!/bin/bash
# Script de setup para gestion-clubes
# Uso: ./setup.sh

set -e

echo "=========================================="
echo "  Setup gestion-clubes"
echo "=========================================="

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 no está instalado"
    exit 1
fi

# Verificar pip
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 no está instalado"
    exit 1
fi

# Crear virtualenv si no existe
if [ ! -d "venv" ]; then
    echo "Creando virtualenv..."
    python3 -m venv venv
fi

# Activar virtualenv
source venv/bin/activate

# Instalar dependencias
echo "Instalando dependencias..."
pip install -r requirements.txt

# Hacer manage.py ejecutable
chmod +x manage.py

# Crear migraciones
echo "Creando migraciones..."
python manage.py makemigrations

# Aplicar migraciones
echo "Aplicando migraciones..."
python manage.py migrate

# Verificar
echo "Verificando instalación..."
python manage.py check

echo ""
echo "=========================================="
echo "  Setup completado!"
echo "=========================================="
echo ""
echo "Para activar el entorno virtual:"
echo "  source venv/bin/activate"
echo ""
echo "Para crear un superusuario:"
echo "  python manage.py createsuperuser"
echo ""
echo "Para iniciar el servidor:"
echo "  python manage.py runserver"
echo ""
