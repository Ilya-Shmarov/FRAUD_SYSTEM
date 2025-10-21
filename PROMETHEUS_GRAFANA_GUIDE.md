# 📊 Полное руководство по использованию Prometheus и Grafana

## ✅ Статус системы: ВСЕ РАБОТАЕТ КОРРЕКТНО!

### 🎯 Результаты диагностики:
- **Django метрики**: ✅ Работают (5 транзакций, 2 мошеннических, 24 HTTP запроса)
- **Prometheus targets**: ✅ Django target UP
- **Prometheus метрики**: ✅ Все метрики доступны
- **Grafana**: ✅ Доступен, Prometheus подключен

## 🔍 Как использовать Prometheus

### 1. Доступ к Prometheus
```
URL: http://localhost:9090
```

### 2. Основные разделы Prometheus:

#### 📊 Status → Targets
- **Назначение**: Проверка источников данных
- **Что смотреть**: 
  - `django` target должен быть в статусе `UP`
  - `Last Scrape` - время последнего сбора данных
  - `Scrape Duration` - время сбора метрик

#### 📈 Graph
- **Назначение**: Запросы и визуализация метрик
- **Как использовать**:
  1. В поле запроса введите: `fraud_detection_transactions_total`
  2. Нажмите `Execute`
  3. Увидите график с данными
  4. Можете изменить временной диапазон

#### 🔍 Основные запросы для тестирования:

```promql
# Общее количество транзакций
fraud_detection_transactions_total

# Количество мошеннических транзакций
fraud_detection_fraud_transactions_total

# Количество обработанных транзакций
fraud_detection_processed_transactions_total

# Общая сумма транзакций
fraud_detection_total_amount

# Сумма мошеннических транзакций
fraud_detection_fraud_amount

# HTTP запросы
http_requests_total

# Время ответа HTTP запросов
http_request_duration_seconds

# Статус сервисов
up
```

#### 📊 Status → Configuration
- **Назначение**: Просмотр конфигурации Prometheus
- **Что смотреть**: Конфигурация сбора метрик с Django

#### 🚨 Alerts
- **Назначение**: Настройка алертов
- **Как использовать**: Создание правил для уведомлений

## 📈 Как использовать Grafana

### 1. Доступ к Grafana
```
URL: http://localhost:3000
Логин: admin
Пароль: admin
```

### 2. Основные разделы Grafana:

#### 🏠 Home Dashboard
- **Назначение**: Главная страница с дашбордами
- **Что делать**: Просмотр доступных дашбордов

#### 📊 Dashboards
- **Назначение**: Просмотр и создание дашбордов
- **Как использовать**:
  1. Нажмите `+` → `Import`
  2. Или создайте новый дашборд
  3. Добавьте панели с метриками

#### 🔧 Data Sources
- **Назначение**: Управление источниками данных
- **Что смотреть**: 
  - `Prometheus` должен быть подключен
  - URL: `http://prometheus:9090`
  - Статус: `Working`

#### 🔍 Explore
- **Назначение**: Исследование данных
- **Как использовать**:
  1. Выберите источник данных: `Prometheus`
  2. Введите запрос: `fraud_detection_transactions_total`
  3. Нажмите `Run query`
  4. Увидите данные в таблице или графике

### 3. Создание дашборда в Grafana:

#### Шаг 1: Создание дашборда
1. Нажмите `+` → `Dashboard`
2. Нажмите `Add panel`
3. Выберите `Time series` или `Stat`

#### Шаг 2: Настройка панели
1. В поле `Query` введите: `fraud_detection_transactions_total`
2. Настройте заголовок: `Total Transactions`
3. Нажмите `Apply`

#### Шаг 3: Добавление дополнительных панелей
```
Панель 1: Total Transactions
Query: fraud_detection_transactions_total
Type: Stat

Панель 2: Fraud Transactions  
Query: fraud_detection_fraud_transactions_total
Type: Stat

Панель 3: Total Amount
Query: fraud_detection_total_amount
Type: Stat

Панель 4: Fraud Amount
Query: fraud_detection_fraud_amount
Type: Stat

Панель 5: HTTP Requests
Query: http_requests_total
Type: Time series

Панель 6: Response Time
Query: http_request_duration_seconds
Type: Time series
```

#### Шаг 4: Сохранение дашборда
1. Нажмите `Save dashboard`
2. Введите название: `Fraud Detection System`
3. Нажмите `Save`

## 🔧 Решение проблем "No Data"

### Если в Grafana показывается "No Data":

#### 1. Проверьте источник данных
1. Перейдите в `Configuration` → `Data Sources`
2. Выберите `Prometheus`
3. Нажмите `Test` - должен показать `Data source is working`

#### 2. Проверьте запрос
1. Перейдите в `Explore`
2. Выберите `Prometheus` как источник данных
3. Введите запрос: `fraud_detection_transactions_total`
4. Нажмите `Run query`

#### 3. Проверьте временной диапазон
1. В правом верхнем углу выберите временной диапазон
2. Попробуйте `Last 5 minutes` или `Last 1 hour`

#### 4. Проверьте Prometheus
1. Откройте http://localhost:9090
2. Перейдите в `Graph`
3. Введите запрос: `fraud_detection_transactions_total`
4. Нажмите `Execute`

### Если в Prometheus нет данных:

#### 1. Проверьте targets
1. Перейдите в `Status` → `Targets`
2. Убедитесь, что `django` target в статусе `UP`

#### 2. Проверьте Django метрики
1. Откройте http://localhost:8000/metrics
2. Убедитесь, что метрики доступны

#### 3. Перезапустите сервисы
```bash
docker-compose restart prometheus grafana
```

## 📊 Доступные метрики:

### Основные метрики системы:
- `fraud_detection_transactions_total` - общее количество транзакций
- `fraud_detection_fraud_transactions_total` - количество мошеннических
- `fraud_detection_processed_transactions_total` - количество обработанных
- `fraud_detection_blocked_transactions_total` - количество заблокированных
- `fraud_detection_total_amount` - общая сумма всех транзакций
- `fraud_detection_fraud_amount` - сумма мошеннических транзакций

### HTTP метрики:
- `http_requests_total` - общее количество HTTP запросов
- `http_request_duration_seconds` - время выполнения HTTP запросов
- `http_requests_total_by_method_*` - запросы по методам
- `http_requests_total_by_status_*` - запросы по статус кодам

### Системные метрики:
- `up` - статус сервисов (1 = работает, 0 = не работает)
- `python_gc_objects_collected_total` - сборка мусора Python
- `python_info` - информация о Python

## 🎯 Быстрые команды для проверки:

### Проверка Django:
```bash
curl http://localhost:8000/metrics | grep fraud_detection
```

### Проверка Prometheus:
```bash
curl "http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total"
```

### Проверка Grafana:
```bash
curl http://localhost:3000/api/health
```

## 🚀 Система готова к использованию!

### ✅ Что работает:
1. **Django метрики** - 5 транзакций, 2 мошеннических, 24 HTTP запроса
2. **Prometheus** - собирает все метрики, target UP
3. **Grafana** - подключен к Prometheus, готов к созданию дашбордов
4. **Telegram уведомления** - работают корректно

### 📋 Следующие шаги:
1. Откройте Prometheus: http://localhost:9090
2. Откройте Grafana: http://localhost:3000 (admin/admin)
3. Создайте дашборд с метриками fraud_detection_*
4. Настройте алерты для мошеннических транзакций
5. Протестируйте систему с новыми транзакциями

**Система мониторинга полностью функциональна! 🎉**
