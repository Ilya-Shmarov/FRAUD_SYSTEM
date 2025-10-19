#!/bin/bash
echo "=== Full System Check ==="

echo "1. Checking scripts..."
./check_scripts.sh

echo -e "\n2. Checking Docker..."
if command -v docker &> /dev/null; then
    echo "✅ Docker is installed"
    if command -v docker-compose &> /dev/null || docker compose version &> /dev/null; then
        echo "✅ Docker Compose is available"
    else
        echo "❌ Docker Compose is not available"
    fi
else
    echo "❌ Docker is not installed"
fi

echo -e "\n3. Checking ports..."
ports=(8000 9090 3000)
for port in "${ports[@]}"; do
    if lsof -i :$port &> /dev/null; then
        echo "❌ Port $port is already in use"
    else
        echo "✅ Port $port is available"
    fi
done

echo -e "\n4. Checking files..."
required_files=("docker-compose.yml" "Dockerfile" "requirements.txt" "manage.py")
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file exists"
    else
        echo "❌ $file is missing"
    fi
done

echo -e "\n5. Checking Django app structure..."
django_files=("app/settings.py" "app/urls.py" "app/wsgi.py" "app/__init__.py")
for file in "${django_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file exists"
    else
        echo "❌ $file is missing"
    fi
done

echo -e "\n=== Full Check Complete ==="
