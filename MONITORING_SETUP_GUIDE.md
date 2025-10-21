# Руководство по настройке мониторинга

## Что было исправлено

### 1. Prometheus конфигурация
- ✅ Обновлен `prometheus/prometheus.yml` с правильными настройками
- ✅ Добавлен `honor_labels: true` для корректной работы метрик
- ✅ Настроен интервал сбора метрик: 5 секунд

### 2. Django метрики
- ✅ Создан `app/monitoring/middleware.py` для автоматического сбора метрик
- ✅ Добавлен middleware в `app/settings.py`
- ✅ Метрики обновляются при каждом HTTP запросе

### 3. Grafana настройка
- ✅ Создан источник данных Prometheus в `grafana/provisioning/datasources/prometheus.yml`
- ✅ Настроен дашборд в `grafana/dashboards/fraud_detection.json`
- ✅ Обновлен `docker-compose.yml` с правильными volume'ами

## Как запустить и проверить

### 1. Запуск системы
```bash
docker-compose up -d
```

### 2. Проверка сервисов
- **Django**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### 3. Что должно отображаться

#### В Prometheus (http://localhost:9090):
- Перейдите в Status → Targets
- Должен быть зеленый статус для `django` job
- В разделе Graph можно искать метрики:
  - `fraud_detection_transactions_total`
  - `fraud_detection_fraud_transactions_total`
  - `fraud_detection_processed_transactions_total`
  - `fraud_detection_blocked_transactions_total`
  - `fraud_detection_total_amount`
  - `fraud_detection_fraud_amount`
  - `http_requests_total`
  - `http_request_duration_seconds`

#### В Grafana (http://localhost:3000):
1. Войдите с логином `admin` и паролем `admin`
2. Перейдите в Dashboards
3. Найдите дашборд "Fraud Detection System"
4. Должны отображаться графики:
   - **Статистика транзакций**: общее количество, мошеннические, обработанные, заблокированные
   - **Суммы транзакций**: общая сумма и сумма мошеннических транзакций
   - **RPS**: запросов в секунду
   - **Время ответа API**: 50-й и 95-й перцентили

### 4. Тестирование метрик

#### Создание тестовых транзакций:
```bash
# Запустите скрипт создания тестовых данных
python create_test_transactions.py
```

#### Проверка метрик в реальном времени:
```bash
# Отправка тестовых запросов
curl -X POST http://localhost:8000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "correlation_id": "test-123",
    "amount": 1000.50,
    "from_account": "test-from",
    "to_account": "test-to"
  }'
```

### 5. Тестирование Telegram уведомлений

#### Настройка переменных окружения:
В `docker-compose.yml` уже настроены:
```yaml
environment:
  - TELEGRAM_BOT_TOKEN=8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk
  - TELEGRAM_CHAT_ID=-1002959475162
```

#### Тестирование:
1. Создайте транзакцию с высоким fraud_score
2. Система автоматически отправит уведомление в Telegram канал
3. Проверьте канал на наличие сообщений

## Возможные проблемы и решения

### 1. Prometheus показывает "No data"
- Проверьте, что Django приложение запущено: `docker-compose ps`
- Проверьте метрики напрямую: http://localhost:8000/metrics
- Убедитесь, что в Prometheus Targets статус зеленый

### 2. Grafana не показывает данные
- Проверьте, что Prometheus работает: http://localhost:9090
- В Grafana перейдите в Configuration → Data Sources
- Убедитесь, что Prometheus источник настроен правильно

### 3. Telegram уведомления не работают
- Проверьте токен бота и ID чата в docker-compose.yml
- Убедитесь, что бот добавлен в канал и имеет права на отправку сообщений
- Проверьте логи: `docker-compose logs web`

## Структура метрик

### Основные метрики системы:
- `fraud_detection_transactions_total` - общее количество транзакций
- `fraud_detection_fraud_transactions_total` - количество мошеннических транзакций
- `fraud_detection_processed_transactions_total` - количество обработанных транзакций
- `fraud_detection_blocked_transactions_total` - количество заблокированных транзакций
- `fraud_detection_total_amount` - общая сумма всех транзакций
- `fraud_detection_fraud_amount` - сумма мошеннических транзакций

### HTTP метрики:
- `http_requests_total` - общее количество HTTP запросов
- `http_request_duration_seconds` - время выполнения HTTP запросов
- `http_requests_total_by_method_*` - запросы по методам (GET, POST)
- `http_requests_total_by_status_*` - запросы по статус кодам

## Мониторинг в реальном времени

После настройки вы сможете:
1. **Отслеживать производительность** - RPS, время ответа
2. **Мониторить мошенничество** - количество и суммы подозрительных транзакций
3. **Получать уведомления** - автоматические алерты в Telegram
4. **Анализировать тренды** - графики за различные периоды времени

Система готова к использованию! 🚀

