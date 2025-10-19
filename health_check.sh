#!/bin/bash
echo "=== Health Check ==="

# Check if services are running
echo "1. Checking Docker services..."
docker compose ps

echo -e "\n2. Checking web service..."
if curl -s http://localhost:8000/ > /dev/null; then
    echo "✅ Web service is running"
else
    echo "❌ Web service is not accessible"
fi

echo -e "\n3. Checking Prometheus..."
if curl -s http://localhost:9090/ > /dev/null; then
    echo "✅ Prometheus is running"
else
    echo "❌ Prometheus is not accessible"
fi

echo -e "\n4. Checking Grafana..."
if curl -s http://localhost:3000/ > /dev/null; then
    echo "✅ Grafana is running"
else
    echo "❌ Grafana is not accessible"
fi

echo -e "\n5. Checking metrics endpoint..."
if curl -s http://localhost:8000/metrics > /dev/null; then
    echo "✅ Metrics endpoint is working"
else
    echo "❌ Metrics endpoint is not working"
fi

echo -e "\n6. Checking API endpoint..."
if curl -s -X POST http://localhost:8000/api/transactions \
    -H "Content-Type: application/json" \
    -d '{"amount": 1000, "from_account": "TEST", "to_account": "TEST", "transaction_type": "transfer", "timestamp": "2024-10-01T12:00:00Z"}' \
    > /dev/null; then
    echo "✅ API endpoint is working"
else
    echo "❌ API endpoint is not working"
fi

echo -e "\n7. Checking database..."
if docker compose exec web python check_db.py > /dev/null 2>&1; then
    echo "✅ Database is accessible"
else
    echo "❌ Database is not accessible"
fi

echo -e "\n=== Health Check Complete ==="
