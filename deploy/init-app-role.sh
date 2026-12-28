#!/bin/sh
set -eu

if [ -z "${AUREVION_APP_DB_PASSWORD:-}" ]; then
  echo "AUREVION_APP_DB_PASSWORD is required" >&2
  exit 1
fi

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  -v app_password="$AUREVION_APP_DB_PASSWORD" <<'EOSQL'
ALTER ROLE aurevion_app WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS PASSWORD :'app_password';
EOSQL
