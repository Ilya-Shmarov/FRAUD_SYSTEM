#!/bin/bash
set -e

echo "Starting Django application..."

# Wait for database
echo "Waiting for database..."
python manage.py makemigrations
python manage.py makemigrations transactions
python manage.py migrate

# Create superuser if it doesn't exist
echo "Creating superuser..."
python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')
    print('Superuser created')
else:
    print('Superuser already exists')
EOF

# Initialize rules
echo "Initializing rules..."
# python init_rules.py

# Start server
echo "Starting server..."
python manage.py runserver 0.0.0.0:8000
