#!/usr/bin/env bash
set -o errexit

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Static collection does not need production database credentials.
DJANGO_SETTINGS_MODULE=config.settings.dev python manage.py collectstatic --noinput
