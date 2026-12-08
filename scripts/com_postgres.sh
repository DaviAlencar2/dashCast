#!/bin/sh
set -eu

# O CI pode fornecer seu próprio PostgreSQL; localmente, usar banco isolado.
if [ -z "${POSTGRES_HOST:-}" ]; then
    export POSTGRES_DB="${POSTGRES_DB:-dashcast}"
    export POSTGRES_USER="${POSTGRES_USER:-dashcast}"
    export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-dashcast-local}"
    docker compose -p dashcast-testes -f docker-compose.yml -f docker-compose.test.yml up -d --wait db
    export POSTGRES_HOST=127.0.0.1
    export POSTGRES_PORT="${TEST_POSTGRES_PORT:-5434}"
fi

exec "$@"
