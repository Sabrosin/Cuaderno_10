#!/usr/bin/env bash

# Detiene la construcción si falla un comando.
set -o errexit

# Instala todos los paquetes registrados en requirements.txt.
pip install -r requirements.txt

# Reúne CSS, logos y demás archivos estáticos para producción.
python manage.py collectstatic --no-input

# Crea o actualiza las tablas de la base de datos de Neon.
python manage.py migrate

# Crea el administrador utilizando las variables de entorno.
# Si el administrador ya existe, permite que la construcción continúe.
python manage.py createsuperuser --no-input || true