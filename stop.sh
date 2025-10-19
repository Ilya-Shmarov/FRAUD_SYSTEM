#!/bin/bash
echo "=== Stopping All Services ==="

echo "Stopping Docker services..."
docker compose down

echo "Checking if any containers are still running..."
if [ $(docker ps -q | wc -l) -gt 0 ]; then
    echo "Some containers are still running:"
    docker ps
    echo "Force stopping all containers..."
    docker stop $(docker ps -q)
fi

echo "Cleaning up..."
docker system prune -f

echo "=== All Services Stopped ==="
