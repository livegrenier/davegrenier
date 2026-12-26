#!/bin/sh
set -e

if [ -n "$SQL_DAVE_HOST" ]; then
  echo "Waiting for PostgreSQL..."
  until nc -z "$SQL_DAVE_HOST" "$SQL_DAVE_PORT"; do sleep 0.5; done
fi

# --fake-initial: the live tables are older than the first migration
python manage.py migrate --noinput --fake-initial
python manage.py collectstatic --noinput

# does nothing but complain when the account already exists
python manage.py createsuperuser --username="$DJANGO_USER" --email="$DJANGO_EMAIL" --noinput || true

# the site runs as "app", which only has to write uploads and resized pictures
chown -R app "$MEDIA_DAVE_ROOT"

exec "$@"
