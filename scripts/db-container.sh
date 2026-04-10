#!/usr/bin/env sh

set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
ENV_FILE="$PROJECT_ROOT/.env"
POSTGRES_DATA_DIR="$PROJECT_ROOT/docker/postgres/data"
POSTGRES_INIT_DIR="$PROJECT_ROOT/docker/postgres/init"
CONTAINER_NAME="${POSTGRES_CONTAINER_NAME:-labgp-web-postgres}"
IMAGE_NAME="${POSTGRES_IMAGE:-pgvector/pgvector:pg17}"

if [ -f "$ENV_FILE" ]; then
  set -a
  # shellcheck disable=SC1090
  . "$ENV_FILE"
  set +a
fi

POSTGRES_DB="${POSTGRES_DB:-labgp_web}"
POSTGRES_USER="${POSTGRES_USER:-labgp_web}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-labgp_web}"
POSTGRES_PORT="${POSTGRES_PORT:-5432}"
TZ_VALUE="${TZ:-America/Sao_Paulo}"

mkdir -p "$POSTGRES_DATA_DIR"

if command -v podman >/dev/null 2>&1; then
  RUNTIME="podman"
elif command -v docker >/dev/null 2>&1; then
  RUNTIME="docker"
else
  echo "Nenhum runtime encontrado. Instale podman ou docker." >&2
  exit 1
fi

container_exists() {
  "$RUNTIME" container exists "$CONTAINER_NAME"
}

is_running() {
  [ "$("$RUNTIME" inspect -f '{{.State.Running}}' "$CONTAINER_NAME" 2>/dev/null || true)" = "true" ]
}

run_container() {
  exec "$RUNTIME" run -d \
    --name "$CONTAINER_NAME" \
    --restart unless-stopped \
    -e POSTGRES_DB="$POSTGRES_DB" \
    -e POSTGRES_USER="$POSTGRES_USER" \
    -e POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
    -e POSTGRES_INITDB_ARGS="--encoding=UTF8" \
    -e TZ="$TZ_VALUE" \
    -p "$POSTGRES_PORT:5432" \
    -v "$POSTGRES_DATA_DIR:/var/lib/postgresql/data:Z" \
    -v "$POSTGRES_INIT_DIR:/docker-entrypoint-initdb.d:ro,Z" \
    "$IMAGE_NAME"
}

ACTION="${1:-up}"

case "$ACTION" in
  up)
    if container_exists; then
      if is_running; then
        echo "Container '$CONTAINER_NAME' ja esta em execucao."
        exit 0
      fi
      exec "$RUNTIME" start "$CONTAINER_NAME"
    fi
    run_container
    ;;
  stop)
    exec "$RUNTIME" stop "$CONTAINER_NAME"
    ;;
  down)
    if container_exists; then
      "$RUNTIME" stop "$CONTAINER_NAME" >/dev/null 2>&1 || true
      exec "$RUNTIME" rm "$CONTAINER_NAME"
    fi
    echo "Container '$CONTAINER_NAME' nao existe."
    ;;
  logs)
    exec "$RUNTIME" logs -f "$CONTAINER_NAME"
    ;;
  ps)
    exec "$RUNTIME" ps -a --filter "name=$CONTAINER_NAME"
    ;;
  status)
    if container_exists; then
      "$RUNTIME" inspect -f 'name={{.Name}} running={{.State.Running}} status={{.State.Status}} image={{.Config.Image}}' "$CONTAINER_NAME"
      exit 0
    fi
    echo "Container '$CONTAINER_NAME' nao existe."
    exit 1
    ;;
  *)
    echo "Uso: $0 {up|stop|down|logs|ps|status}" >&2
    exit 1
    ;;
esac
