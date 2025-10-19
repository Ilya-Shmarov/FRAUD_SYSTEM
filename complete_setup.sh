#!/bin/bash
echo "=== Complete System Setup ==="

echo "1. Updating all scripts..."
chmod +x update_scripts.sh
./update_scripts.sh

echo -e "\n2. Running full check..."
chmod +x full_check.sh
./full_check.sh

echo -e "\n3. Setting up all services..."
chmod +x setup_all.sh
./setup_all.sh

echo -e "\n4. Running health check..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n5. Running full test..."
docker compose exec web python full_test.py

echo -e "\n=== Complete Setup Finished ==="
echo "System is fully configured and ready to use!"
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- Metrics: http://localhost:8000/metrics"
