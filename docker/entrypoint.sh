#!/usr/bin/env sh
set -euo pipefail

echo "[entrypoint] alembic upgrade head ..."
alembic upgrade head

echo "[entrypoint] start app ..."
exec "$@"
