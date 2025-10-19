#!/bin/bash
echo "=== System Status ==="

echo "1. Docker containers:"
docker compose ps

echo -e "\n2. Service health checks:"
echo "Django (web):"
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ || echo "Not accessible"

echo -e "\nPrometheus:"
curl -s -o /dev/null -w "%{http_code}" http://localhost:9090/ || echo "Not accessible"

echo -e "\nGrafana:"
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ || echo "Not accessible"

echo -e "\n3. Recent logs:"
echo "Web logs:"
docker compose logs --tail=5 web

echo -e "\nWorker logs:"
docker compose logs --tail=5 worker

echo -e "\n4. Database check:"
docker compose exec web python check_db.py 2>/dev/null || echo "Database not accessible"

echo -e "\n=== Status Complete ==="
