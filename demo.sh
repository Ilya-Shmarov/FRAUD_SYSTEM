#!/bin/bash
echo "=== Fraud Detection System Demo ==="

echo "1. Starting system..."
docker compose up -d

echo "2. Waiting for services to start..."
sleep 15

echo "3. Checking system status..."
./status.sh

echo "4. Running full test..."
docker compose exec web python full_test.py

echo "5. Setting up Grafana..."
docker compose exec web python setup_grafana.py

echo "6. Final status check..."
./status.sh

echo -e "\n=== Demo Complete ==="
echo "Access points:"
echo "- Django Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- API Test: http://localhost:8000/api/transactions"
echo "- Metrics: http://localhost:8000/metrics"
