#!/bin/bash
echo "=== Restarting System ==="

echo "Stopping all services..."
docker compose down

echo "Removing old containers and volumes..."
docker compose down -v
docker system prune -f

echo "Building and starting services..."
docker compose up --build -d

echo "Waiting for services to start..."
sleep 10

echo "Checking service status..."
docker compose ps

echo "=== System Restarted ==="
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
