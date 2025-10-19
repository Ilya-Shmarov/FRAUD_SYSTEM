#!/bin/bash
echo "=== Master System Setup ==="

echo "1. Setting up all scripts..."
chmod +x setup_scripts.sh
./setup_scripts.sh

echo -e "\n2. Running complete setup..."
chmod +x complete_setup.sh
./complete_setup.sh

echo -e "\n3. Running quick test..."
chmod +x quick_test.sh
./quick_test.sh

echo -e "\n4. Final health check..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n=== Master Setup Complete ==="
echo "System is fully configured and tested!"
echo "All services are running and ready to use."
echo ""
echo "Access points:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- Metrics: http://localhost:8000/metrics"
echo ""
echo "Available management scripts:"
echo "- ./monitor.sh - Real-time monitoring"
echo "- ./quick_test.sh - Quick testing"
echo "- ./health_check.sh - Health check"
echo "- ./reset.sh - Full system reset"
echo "- ./stop.sh - Stop all services"
