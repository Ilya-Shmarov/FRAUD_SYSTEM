#!/bin/bash
echo "=== Cleaning System ==="

echo "Stopping services..."
docker compose down

echo "Removing containers and volumes..."
docker compose down -v

echo "Removing images..."
docker compose down --rmi all

echo "Cleaning Docker system..."
docker system prune -f

echo "Removing local files..."
rm -f *.log
rm -rf __pycache__
rm -rf app/__pycache__
rm -rf app/*/__pycache__

echo "=== System Cleaned ==="
echo "Run './restart.sh' to start fresh"
