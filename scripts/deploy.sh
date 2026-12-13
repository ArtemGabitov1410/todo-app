#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

export APP_IMAGE="${1:-todo-app:local}"

if [[ "$APP_IMAGE" != "todo-app:local" ]]; then
    docker pull "$APP_IMAGE"
fi

docker compose up -d --remove-orphans

for i in $(seq 1 30); do
    if curl -fsS http://localhost:8000/health; then
        echo
        echo "Deployment successful!"
        docker compose ps
        exit 0
    fi

    sleep 2
done

echo "Deployment failed: health check error"
docker compose logs app
exit 1