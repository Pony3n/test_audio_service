#!/usr/bin/env sh
set -eu
URL="${1:-http://localhost:8000/health/ready}"
curl -fsS "$URL" >/dev/null
