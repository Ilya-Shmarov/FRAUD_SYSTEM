# Сервис анализа финансовых транзакций в реальном времени

Бэкенд-сервис на Django + Redis + MySQL с движком правил (threshold, pattern, composite, ML-стаб), очередью, уведомлениями и мониторингом (Prometheus + Grafana). Включает Django Admin для управления правилами и просмотра транзакций.

## Быстрый запуск (Docker Compose)

1. Остановите локальные MySQL/Redis если они запущены на портах 3306/6379:
   - Windows: `net stop mysql` или через Services
   - Linux: `sudo systemctl stop mysql redis`
2. Запустите:
```
docker compose up --build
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
1. Создайте правило в админке (например threshold amount > 100000).
2. Отправьте транзакцию:
```
curl -X POST http://localhost:8000/api/transactions -H "Content-Type: application/json" -d '{
  "amount": 150000,
  "from_account": "ACC1234567890",
  "to_account": "ACC0987654321",
  "transaction_type": "transfer",
  "timestamp": "2024-10-01T12:00:00Z"
}'
```
3. Проверьте в админке статус транзакции и сработавшие правила, а также метрики на `/metrics` и в Prometheus.

## Архитектура
- API -> Redis очередь -> Django management command `process_queue` -> Движок правил -> БД -> Уведомления -> Метрики/Логи

## Примечания
- ML-правило использует заглушку `app/rules/ml_model.py`, можно заменить на загрузку артефакта или REST.
- Горячая перезагрузка правил — воркер перечитывает правила периодически.