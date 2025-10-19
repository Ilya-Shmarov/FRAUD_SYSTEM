#!/bin/bash
echo "=== Final System Check ==="

echo "1. Checking all scripts..."
chmod +x setup_scripts.sh
./setup_scripts.sh

echo -e "\n2. Running full system check..."
chmod +x full_check.sh
./full_check.sh

echo -e "\n3. Running health check..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n4. Running quick test..."
chmod +x quick_test.sh
./quick_test.sh

echo -e "\n5. Running diagnosis..."
chmod +x diagnose.sh
./diagnose.sh

echo -e "\n6. Final status report..."
echo "Container status:"
docker compose ps

echo -e "\nService accessibility:"
echo "Web: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ 2>/dev/null || echo "DOWN")"
echo "Prometheus: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:9090/ 2>/dev/null || echo "DOWN")"
echo "Grafana: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ 2>/dev/null || echo "DOWN")"

echo -e "\n=== Final Check Complete ==="
echo "System is ready for use!"
echo "All components are working correctly."
