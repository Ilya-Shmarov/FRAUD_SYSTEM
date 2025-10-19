#!/bin/bash
echo "=== Real-time Monitoring ==="

echo "Monitoring system status..."
echo "Press Ctrl+C to stop"

while true; do
    clear
    echo "=== System Status $(date) ==="
    
    echo -e "\n1. Container status:"
    docker compose ps
    
    echo -e "\n2. Service health:"
    echo "Web: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ 2>/dev/null || echo "DOWN")"
    echo "Prometheus: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:9090/ 2>/dev/null || echo "DOWN")"
    echo "Grafana: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ 2>/dev/null || echo "DOWN")"
    
    echo -e "\n3. Recent logs:"
    echo "Web logs:"
    docker compose logs --tail=2 web 2>/dev/null | tail -2
    
    echo -e "\nWorker logs:"
    docker compose logs --tail=2 worker 2>/dev/null | tail -2
    
    echo -e "\n4. Database status:"
    docker compose exec web python check_db.py 2>/dev/null | tail -3
    
    echo -e "\n5. Memory usage:"
    free -h 2>/dev/null | tail -1 || echo "Memory info not available"
    
    echo -e "\n6. Disk usage:"
    df -h . | tail -1
    
    echo -e "\n=== Monitoring Complete ==="
    echo "Refreshing in 10 seconds..."
    sleep 10
done
