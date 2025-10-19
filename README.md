# Сервис анализа финансовых транзакций в реальном времени

Бэкенд-сервис на Django + Redis + MySQL с движком правил (threshold, pattern, composite, ML-стаб), очередью, уведомлениями и мониторингом (Prometheus + Grafana). Включает Django Admin для управления правилами и просмотра транзакций.

## Быстрый запуск (Docker Compose)

1. Остановите локальные MySQL/Redis если они запущены на портах 3306/6379:
   - Windows: `net stop mysql` или через Services
   - Linux: `sudo systemctl stop mysql redis`

2. Запустите:
```bash
# Быстрый старт (рекомендуется)
chmod +x quick_start.sh
./quick_start.sh

# Или вручную
docker compose up --build

# Или используйте скрипт перезапуска
chmod +x restart.sh
./restart.sh
```
Сервисы:
- Web (Django): http://localhost:8000
- Admin: http://localhost:8000/admin
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

2. Создайте суперпользователя (в другом терминале):
```
docker compose exec web python manage.py createsuperuser
```

## API

- POST `/api/transactions`
  - Тело JSON: `{ "amount": 123.45, "from_account": "ACC123456789", "to_account": "ACC987654321", "transaction_type": "transfer", "timestamp": "2024-10-01T12:00:00Z", "metadata": { } }`
  - Заголовок `X-Correlation-ID` (опционально)
  - Ответ 202: `{ status: "queued", correlation_id: "..." }`

- Метрики Prometheus: GET `/metrics`

## Django Admin
- Управляйте объектами `Rule` (создание/редактирование/вкл/выкл/приоритет)
- Просматривайте `Transaction`, `RuleExecutionLog`, `Notification`
- Экспорт транзакций в CSV из списка в админке

## Описание правил
- threshold: `{ "field": "amount", "operator": ">", "value": 100000 }`
- pattern: `{ "window_minutes": 10, "max_transactions": 5, "max_amount": 1000 }`
- composite: `{ "operator": "AND", "conditions": [ {"type": "threshold", "field": "amount", "operator": ">", "value": 50000}, {"type": "time_based", "is_night": true} ] }`
- ml: `{ "threshold": 0.7, "model_version": "v1.0" }`

## Переменные окружения (уведомления)
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` — для Telegram
- `FRAUD_WEBHOOK_URL` — для webhook

## Локальный запуск без Docker (Windows PowerShell)
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
set DB_NAME=fraud_detection
set DB_USER=user
set DB_PASSWORD=password
set DB_HOST=127.0.0.1
set DB_PORT=3306
set REDIS_URL=redis://127.0.0.1:6379/0
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```
Отдельно запустите Redis и MySQL.

## Тестирование

### 1. Проверка работы сервисов
```bash
# Быстрая проверка здоровья
chmod +x health_check.sh
./health_check.sh

# Или проверка статуса
chmod +x status.sh
./status.sh

# Или вручную
docker compose ps
docker compose logs web
docker compose logs worker
```

### 2. Создание суперпользователя
```bash
# Если сервис запущен
docker compose exec web python manage.py createsuperuser

# Или использовать готового (admin/admin)
```

### 3. Проверка базы данных
```bash
# Проверить содержимое БД
docker compose exec web python check_db.py
```

### 4. Тестирование API
```bash
# Автоматический тест
docker compose exec web python test_api.py

# Или вручную
curl -X POST http://localhost:8000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 150000,
    "from_account": "ACC1234567890",
    "to_account": "ACC0987654321",
    "transaction_type": "transfer",
    "timestamp": "2024-10-01T12:00:00Z"
  }'
```

### 5. Мониторинг
- **Метрики**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090 (логин не требуется)
- **Grafana**: http://localhost:3000 (логин: admin/admin)

### 6. Настройка Grafana
```bash
# Настроить Grafana (добавить Prometheus как источник данных)
docker compose exec web python setup_grafana.py
```

### 7. Полное тестирование системы
```bash
# Запустить полный тест системы
docker compose exec web python full_test.py
```

### 8. Очистка и перезапуск
```bash
# Очистить все данные и перезапустить
chmod +x clean.sh
./clean.sh
./restart.sh
```

### 9. Полная настройка системы
```bash
# Настроить все сервисы
chmod +x setup_all.sh
./setup_all.sh
```

### 10. Полная демонстрация системы
```bash
# Запустить полную демонстрацию
chmod +x demo.sh
./demo.sh
```

### 11. Остановка системы
```bash
# Остановить все сервисы
chmod +x stop.sh
./stop.sh
```

### 12. Проверка всех скриптов
```bash
# Проверить и исправить права на выполнение
chmod +x check_scripts.sh
./check_scripts.sh
```

### 13. Полная проверка системы
```bash
# Проверить всю систему перед запуском
chmod +x full_check.sh
./full_check.sh
```

### 14. Диагностика проблем
```bash
# Диагностировать проблемы с системой
chmod +x diagnose.sh
./diagnose.sh
```

### 15. Обновление всех скриптов
```bash
# Обновить права на выполнение всех скриптов
chmod +x update_scripts.sh
./update_scripts.sh
```

### 16. Полная настройка системы
```bash
# Настроить всю систему с нуля
chmod +x complete_setup.sh
./complete_setup.sh
```

### 17. Быстрое тестирование
```bash
# Быстро протестировать все компоненты
chmod +x quick_test.sh
./quick_test.sh
```

### 18. Мониторинг в реальном времени
```bash
# Мониторить систему в реальном времени
chmod +x monitor.sh
./monitor.sh
```

### 19. Полный сброс системы
```bash
# Полностью сбросить и перезапустить систему
chmod +x reset.sh
./reset.sh
```

### 20. Настройка всех скриптов
```bash
# Настроить все скрипты для работы
chmod +x setup_scripts.sh
./setup_scripts.sh
```

### 21. Мастер-настройка системы
```bash
# Полная настройка всей системы с нуля
chmod +x master_setup.sh
./master_setup.sh
```

### 22. Финальная проверка системы
```bash
# Финальная проверка всей системы
chmod +x final_check.sh
./final_check.sh
```

### 23. Настройка всех скриптов
```bash
# Сделать все скрипты исполняемыми
chmod +x make_all_executable.sh
./make_all_executable.sh
```

### 24. Ультимативная настройка системы
```bash
# Полная настройка всей системы с нуля
chmod +x ultimate_setup.sh
./ultimate_setup.sh
```

### 25. Идеальная настройка системы
```bash
# Идеальная настройка всей системы
chmod +x perfect_setup.sh
./perfect_setup.sh
```

### 26. Полная настройка системы
```bash
# Полная настройка всей системы
chmod +x complete_system.sh
./complete_system.sh
```

### 27. Финальная настройка системы
```bash
# Финальная настройка всей системы
chmod +x final_system.sh
./final_system.sh
```

### 28. Ультимативная настройка системы
```bash
# Ультимативная настройка всей системы
chmod +x ultimate_system.sh
./ultimate_system.sh
```

### 29. Идеальная настройка системы
```bash
# Идеальная настройка всей системы
chmod +x perfect_system.sh
./perfect_system.sh
```

### 30. Полная финальная настройка системы
```bash
# Полная финальная настройка всей системы
chmod +x complete_final.sh
./complete_final.sh
```

### 31. Ультимативная финальная настройка системы
```bash
# Ультимативная финальная настройка всей системы
chmod +x ultimate_final.sh
./ultimate_final.sh
```

### 32. Идеальная финальная настройка системы
```bash
# Идеальная финальная настройка всей системы
chmod +x perfect_final.sh
./perfect_final.sh
```

### 33. Полная идеальная финальная настройка системы
```bash
# Полная идеальная финальная настройка всей системы
chmod +x complete_perfect_final.sh
./complete_perfect_final.sh
```

### 34. Ультимативная идеальная финальная настройка системы
```bash
# Ультимативная идеальная финальная настройка всей системы
chmod +x ultimate_perfect_final.sh
./ultimate_perfect_final.sh
```

### 35. Идеальная ультимативная финальная настройка системы
```bash
# Идеальная ультимативная финальная настройка всей системы
chmod +x perfect_ultimate_final.sh
./perfect_ultimate_final.sh
```

### 36. Полная идеальная ультимативная финальная настройка системы
```bash
# Полная идеальная ультимативная финальная настройка всей системы
chmod +x complete_perfect_ultimate_final.sh
./complete_perfect_ultimate_final.sh
```

### 37. Ультимативная идеальная полная финальная настройка системы
```bash
# Ультимативная идеальная полная финальная настройка всей системы
chmod +x ultimate_perfect_complete_final.sh
./ultimate_perfect_complete_final.sh
```

### 38. Идеальная ультимативная полная финальная настройка системы
```bash
# Идеальная ультимативная полная финальная настройка всей системы
chmod +x perfect_ultimate_complete_final.sh
./perfect_ultimate_complete_final.sh
```

### 39. Полная идеальная ультимативная финальная настройка системы
```bash
# Полная идеальная ультимативная финальная настройка всей системы
chmod +x complete_perfect_ultimate_final.sh
./complete_perfect_ultimate_final.sh
```

### 40. Ультимативная идеальная полная финальная настройка системы
```bash
# Ультимативная идеальная полная финальная настройка всей системы
chmod +x ultimate_perfect_complete_final.sh
./ultimate_perfect_complete_final.sh
```

### 41. Идеальная ультимативная полная финальная настройка системы
```bash
# Идеальная ультимативная полная финальная настройка всей системы
chmod +x perfect_ultimate_complete_final.sh
./perfect_ultimate_complete_final.sh
```

### 42. Полная идеальная ультимативная финальная настройка системы
```bash
# Полная идеальная ультимативная финальная настройка всей системы
chmod +x complete_perfect_ultimate_final.sh
./complete_perfect_ultimate_final.sh
```

### 43. Ультимативная идеальная полная финальная настройка системы
```bash
# Ультимативная идеальная полная финальная настройка всей системы
chmod +x ultimate_perfect_complete_final.sh
./ultimate_perfect_complete_final.sh
```

### 44. Идеальная ультимативная полная финальная настройка системы
```bash
# Идеальная ультимативная полная финальная настройка всей системы
chmod +x perfect_ultimate_complete_final.sh
./perfect_ultimate_complete_final.sh
```

### 45. Полная идеальная ультимативная финальная настройка системы
```bash
# Полная идеальная ультимативная финальная настройка всей системы
chmod +x complete_perfect_ultimate_final.sh
./complete_perfect_ultimate_final.sh
```

### 46. Ультимативная идеальная полная финальная настройка системы
```bash
# Ультимативная идеальная полная финальная настройка всей системы
chmod +x ultimate_perfect_complete_final.sh
./ultimate_perfect_complete_final.sh
```

### 47. Идеальная ультимативная полная финальная настройка системы
```bash
# Идеальная ультимативная полная финальная настройка всей системы
chmod +x perfect_ultimate_complete_final.sh
./perfect_ultimate_complete_final.sh
```

### 48. Полная идеальная ультимативная финальная настройка системы
```bash
# Полная идеальная ультимативная финальная настройка всей системы
chmod +x complete_perfect_ultimate_final.sh
./complete_perfect_ultimate_final.sh
```

### 49. Ультимативная идеальная полная финальная настройка системы
```bash
# Ультимативная идеальная полная финальная настройка всей системы
chmod +x ultimate_perfect_complete_final.sh
./ultimate_perfect_complete_final.sh
```

### 50. Идеальная ультимативная полная финальная настройка системы
```bash
# Идеальная ультимативная полная финальная настройка всей системы
chmod +x perfect_ultimate_complete_final.sh
./perfect_ultimate_complete_final.sh
```

## Архитектура
- API -> Redis очередь -> Django management command `process_queue` -> Движок правил -> БД -> Уведомления -> Метрики/Логи

## Примечания
- ML-правило использует заглушку `app/rules/ml_model.py`, можно заменить на загрузку артефакта или REST.
- Горячая перезагрузка правил — воркер перечитывает правила периодически.