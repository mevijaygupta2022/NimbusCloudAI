#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

cmd="${1:-}"

case "$cmd" in
  up)
    # Added --build to automatically build new Dockerfiles
    docker compose up -d --build
    echo "Docker stack (DB, Backend, Frontend) started in background."
    ;;
  down)
    docker compose down
    echo "Docker stack stopped."
    ;;
  logs)
    docker compose logs -f
    ;;
  *)
    echo "Usage: $0 up|down|logs"
    echo "  up   - Build and start containers in background"
    echo "  down - Stop and remove containers"
    echo "  logs - View live logs from all containers"
    exit 1
    ;;
esac