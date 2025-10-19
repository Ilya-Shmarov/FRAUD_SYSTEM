#!/bin/bash
echo "=== Quick Start ==="

echo "1. Making scripts executable..."
chmod +x *.sh

echo "2. Starting system..."
docker compose up --build -d

echo "3. Waiting for services..."
sleep 20

echo "4. Running tests..."
docker compose exec web python full_test.py

echo -e "\n=== Quick Start Complete ==="
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- Metrics: http://localhost:8000/metrics"
