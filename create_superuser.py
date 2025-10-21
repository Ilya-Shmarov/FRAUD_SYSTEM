#!/usr/bin/env python3
"""
Создание суперпользователя для Django admin
"""
import os
import sys
import django
from pathlib import Path

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from django.contrib.auth.models import User

def create_superuser():
    """Создание суперпользователя"""
    username = 'admin'
    email = 'admin@example.com'
    password = 'admin123'
    
    try:
        # Проверяем, существует ли уже пользователь
        if User.objects.filter(username=username).exists():
            print(f"✅ Пользователь {username} уже существует")
            return
        
        # Создаем суперпользователя
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        
        print(f"✅ Суперпользователь создан:")
        print(f"   Логин: {username}")
        print(f"   Пароль: {password}")
        print(f"   Email: {email}")
        print(f"\n🌐 Доступ к admin панели: http://localhost:8000/admin/")
        
    except Exception as e:
        print(f"❌ Ошибка при создании суперпользователя: {e}")

if __name__ == "__main__":
    create_superuser()

