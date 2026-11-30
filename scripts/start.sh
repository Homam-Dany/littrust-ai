#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
if [[ ! -e .env ]]; then
    (
        umask 077
        set -o noclobber
        password="$(openssl rand -hex 32)"
        printf 'POSTGRES_PASSWORD=%s\n' "$password" > .env
    )
fi
docker compose up -d --build --wait --wait-timeout 180
if [[ "${1:-}" == "--load-demo" ]]; then
    docker compose exec -T api python -m littrust.cli load-demo data/samples/demo-catalog.csv
fi
docker compose port web 8080
