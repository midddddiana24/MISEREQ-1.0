#!/bin/sh
set -eu

: "${APP_KEY:?Set a stable Laravel APP_KEY in Render Environment.}"
: "${DB_HOST:?Set the external MySQL DB_HOST in Render Environment.}"
: "${DB_DATABASE:=${DB_NAME:-}}"
: "${DB_DATABASE:?Set DB_DATABASE to the external MySQL database name.}"
: "${DB_USERNAME:?Set DB_USERNAME in Render Environment.}"
export DB_DATABASE

if [ -z "${APP_URL:-}" ] && [ -n "${RENDER_EXTERNAL_URL:-}" ]; then
    export APP_URL="$RENDER_EXTERNAL_URL"
fi

case "${PORT:-10000}" in
    ''|*[!0-9]*) echo 'PORT must be numeric.' >&2; exit 1 ;;
esac
sed -i "s/^Listen 80$/Listen ${PORT:-10000}/" /etc/apache2/ports.conf
sed -i "s/\*:10000/*:${PORT:-10000}/" /etc/apache2/sites-available/000-default.conf

# Opt in only after verifying the external database target. Never seed here.
if [ "${RUN_MIGRATIONS:-false}" = "true" ]; then
    su -s /bin/sh www-data -c 'php artisan migrate --force --no-interaction'
fi

apache2ctl configtest
exec apache2-foreground
