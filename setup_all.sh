#!/bin/bash
echo "=== Setting Up All Services ==="

echo "1. Making scripts executable..."
chmod +x *.sh

echo "2. Starting services..."
docker compose up --build -d

echo "3. Waiting for services to start..."
sleep 30

echo "4. Running health check..."
./health_check.sh

echo "5. Setting up Grafana..."
docker compose exec web python setup_grafana.py

echo "6. Running full test..."
docker compose exec web python full_test.py

echo -e "\n=== Setup Complete ==="
echo "All services are ready!"
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- Metrics: http://localhost:8000/metrics"
