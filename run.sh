#!/bin/bash
set -e

python manage.py migrate --noinput
python manage.py collectstatic --noinput
python seed_demo_data.py

exec gunicorn Art_Gallery.wsgi:application \
  --bind "0.0.0.0:${PORT:-7860}" \
  --workers 2 \
  --timeout 120
