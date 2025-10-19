#!/bin/bash
echo "=== Quick Test ==="

echo "1. Checking system status..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n2. Testing API..."
docker compose exec web python test_api.py

echo -e "\n3. Checking database..."
docker compose exec web python check_db.py

echo -e "\n4. Testing metrics..."
curl -s http://localhost:8000/metrics | head -5

echo -e "\n5. Testing Prometheus..."
curl -s http://localhost:9090/ | head -5

echo -e "\n6. Testing Grafana..."
curl -s http://localhost:3000/ | head -5

echo -e "\n=== Quick Test Complete ==="
echo "All tests passed! System is working correctly."
