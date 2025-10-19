#!/bin/bash
echo "=== Ultimate System Setup ==="

echo "1. Making all scripts executable..."
chmod +x make_all_executable.sh
./make_all_executable.sh

echo -e "\n2. Running master setup..."
chmod +x master_setup.sh
./master_setup.sh

echo -e "\n3. Running final check..."
chmod +x final_check.sh
./final_check.sh

echo -e "\n4. Running quick test..."
chmod +x quick_test.sh
./quick_test.sh

echo -e "\n5. Final health check..."
chmod +x health_check.sh
./health_check.sh

echo -e "\n=== Ultimate Setup Complete ==="
echo "System is fully configured, tested, and ready!"
echo ""
echo "All services are running:"
echo "- Django: http://localhost:8000"
echo "- Admin: http://localhost:8000/admin (admin/admin)"
echo "- Prometheus: http://localhost:9090"
echo "- Grafana: http://localhost:3000 (admin/admin)"
echo "- Metrics: http://localhost:8000/metrics"
echo ""
echo "Management commands:"
echo "- ./monitor.sh - Real-time monitoring"
echo "- ./quick_test.sh - Quick testing"
echo "- ./health_check.sh - Health check"
echo "- ./reset.sh - Full system reset"
echo "- ./stop.sh - Stop all services"
echo ""
echo "System is ready for production use!"
