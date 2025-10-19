#!/bin/bash
echo "=== System Diagnosis ==="

echo "1. Docker status:"
docker --version 2>/dev/null || echo "Docker not found"
docker compose version 2>/dev/null || echo "Docker Compose not found"

echo -e "\n2. Container status:"
docker compose ps 2>/dev/null || echo "No containers running"

echo -e "\n3. Service accessibility:"
echo "Web (Django):"
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ 2>/dev/null || echo "Not accessible"

echo -e "\nPrometheus:"
curl -s -o /dev/null -w "%{http_code}" http://localhost:9090/ 2>/dev/null || echo "Not accessible"

echo -e "\nGrafana:"
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ 2>/dev/null || echo "Not accessible"

echo -e "\n4. Recent logs:"
echo "Web logs:"
docker compose logs --tail=3 web 2>/dev/null || echo "No web logs"

echo -e "\nWorker logs:"
docker compose logs --tail=3 worker 2>/dev/null || echo "No worker logs"

echo -e "\n5. Port usage:"
netstat -tulpn 2>/dev/null | grep -E ":(8000|9090|3000)" || echo "No services on required ports"

echo -e "\n6. Disk space:"
df -h . | tail -1

echo -e "\n7. Memory usage:"
free -h 2>/dev/null || echo "Memory info not available"

echo -e "\n=== Diagnosis Complete ==="
