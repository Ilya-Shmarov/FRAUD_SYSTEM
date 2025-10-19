#!/bin/bash
echo "=== System Reset ==="

echo "1. Stopping all services..."
docker compose down

echo "2. Removing all containers and volumes..."
docker compose down -v

echo "3. Removing images..."
docker compose down --rmi all

echo "4. Cleaning Docker system..."
docker system prune -f

echo "5. Removing local files..."
rm -f *.log
rm -rf __pycache__
rm -rf app/__pycache__
rm -rf app/*/__pycache__

echo "6. Rebuilding and starting services..."
docker compose up --build -d

echo "7. Waiting for services to start..."
sleep 30

echo "8. Running health check..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n=== System Reset Complete ==="
echo "System has been reset and restarted"
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
