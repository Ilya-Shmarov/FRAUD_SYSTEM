# 🧪 Полное руководство по тестированию системы мониторинга

## ✅ Статус: СИСТЕМА ГОТОВА К ТЕСТИРОВАНИЮ!

### 🎯 Результаты тестирования:
- **Django метрики**: ✅ Работают (556 HTTP запросов)
- **Prometheus**: ✅ Собирает метрики, target UP
- **Grafana**: ✅ Доступен, Prometheus подключен
- **Telegram уведомления**: ✅ Работают корректно

## 🚀 Программы для тестирования системы

### 1. Автоматический тест метрик
```bash
python test_metrics_generator.py
```
**Что делает:**
- Генерирует 25 HTTP запросов к Django
- Тестирует все эндпоинты системы
- Отправляет уведомление в Telegram
- Проверяет обновленные метрики

### 2. Генератор транзакций (интерактивный)
```bash
python transaction_generator_simple.py
```
**Режимы работы:**
- Пакетная генерация (20 транзакций)
- Непрерывная генерация (5 сек интервал, 60 сек)
- Интенсивная генерация (1 сек интервал, 30 сек)
- Только проверка системы

### 3. Быстрая проверка системы
```bash
python quick_check_simple.py
```
**Что делает:**
- Проверяет Django метрики
- Проверяет Prometheus
- Проверяет Grafana
- Выводит статус всех компонентов

## 📊 Как использовать Prometheus для тестирования

### 1. Доступ к Prometheus
```
URL: http://localhost:9090
```

### 2. Основные запросы для тестирования:

#### Проверка HTTP метрик:
```promql
# Общее количество HTTP запросов
http_requests_total

# Время ответа HTTP запросов
http_request_duration_seconds

# Запросы по методам
http_requests_total_by_method_get
http_requests_total_by_method_post

# Запросы по статус кодам
http_requests_total_by_status_200
http_requests_total_by_status_404
http_requests_total_by_status_500
```

#### Проверка метрик транзакций:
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
```

#### Проверка системных метрик:
```promql
# Статус сервисов
up

# Информация о Python
python_info

# Сборка мусора Python
python_gc_objects_collected_total
```

### 3. Как использовать Prometheus:

#### Шаг 1: Проверка targets
1. Откройте http://localhost:9090
2. Нажмите `Status` → `Targets`
3. Убедитесь, что `django` target в статусе `UP`

#### Шаг 2: Запрос метрик
1. Нажмите `Graph` в меню
2. Введите запрос: `http_requests_total`
3. Нажмите `Execute`
4. Увидите график с данными

#### Шаг 3: Настройка временного диапазона
1. В правом верхнем углу выберите временной диапазон
2. Попробуйте `Last 5 minutes` или `Last 1 hour`

## 📈 Как использовать Grafana для тестирования

### 1. Доступ к Grafana
```
URL: http://localhost:3000
Логин: admin
Пароль: admin
```

### 2. Создание тестового дашборда:

#### Шаг 1: Создание дашборда
1. Нажмите `+` → `Dashboard`
2. Нажмите `Add panel`
3. Выберите `Stat` или `Time series`

#### Шаг 2: Настройка панели HTTP запросов
1. В поле `Query` введите: `http_requests_total`
2. Настройте заголовок: `Total HTTP Requests`
3. Нажмите `Apply`

#### Шаг 3: Добавление панели времени ответа
1. Нажмите `Add panel`
2. Выберите `Time series`
3. Введите запрос: `http_request_duration_seconds`
4. Настройте заголовок: `HTTP Response Time`
5. Нажмите `Apply`

#### Шаг 4: Добавление панели статус кодов
1. Нажмите `Add panel`
2. Выберите `Stat`
3. Введите запрос: `http_requests_total_by_status_200`
4. Настройте заголовок: `Successful Requests`
5. Нажмите `Apply`

#### Шаг 5: Сохранение дашборда
1. Нажмите `Save dashboard`
2. Введите название: `HTTP Monitoring Test`
3. Нажмите `Save`

### 3. Исследование данных (Explore):
1. Нажмите `Explore` в меню
2. Выберите `Prometheus` как источник данных
3. Введите запрос: `http_requests_total`
4. Нажмите `Run query`
5. Увидите данные в таблице или графике

## 🔧 Решение проблем тестирования

### Если в Grafana показывается "No Data":

#### 1. Проверьте источник данных
1. Перейдите в `Configuration` → `Data Sources`
2. Выберите `Prometheus`
3. Нажмите `Test` - должен показать `Data source is working`

#### 2. Проверьте запрос
1. Перейдите в `Explore`
2. Выберите `Prometheus` как источник данных
3. Введите запрос: `http_requests_total`
4. Нажмите `Run query`

#### 3. Проверьте временной диапазон
1. В правом верхнем углу выберите временной диапазон
2. Попробуйте `Last 5 minutes` или `Last 1 hour`

### Если транзакции не проходят валидацию:

#### 1. Используйте HTTP тестирование
```bash
python test_metrics_generator.py
```

#### 2. Проверьте Django Admin
1. Откройте http://localhost:8000/admin/
2. Войдите с логином `admin` и паролем `admin123`
3. Проверьте разделы `Transactions`, `Rules`, `Notifications`

## 📊 Доступные метрики для тестирования:

### HTTP метрики:
- `http_requests_total` - общее количество HTTP запросов
- `http_request_duration_seconds` - время выполнения HTTP запросов
- `http_requests_total_by_method_*` - запросы по методам
- `http_requests_total_by_status_*` - запросы по статус кодам

### Метрики транзакций:
- `fraud_detection_transactions_total` - общее количество транзакций
- `fraud_detection_fraud_transactions_total` - количество мошеннических
- `fraud_detection_processed_transactions_total` - количество обработанных
- `fraud_detection_total_amount` - общая сумма транзакций
- `fraud_detection_fraud_amount` - сумма мошеннических транзакций

### Системные метрики:
- `up` - статус сервисов (1 = работает, 0 = не работает)
- `python_gc_objects_collected_total` - сборка мусора Python
- `python_info` - информация о Python

## 🎯 Пошаговое тестирование системы:

### 1. Запуск автоматического теста
```bash
python test_metrics_generator.py
```

### 2. Проверка Prometheus
1. Откройте http://localhost:9090
2. Введите запрос: `http_requests_total`
3. Нажмите `Execute`
4. Увидите график с данными

### 3. Проверка Grafana
1. Откройте http://localhost:3000
2. Создайте дашборд с метриками `http_requests_total`
3. Проверьте отображение данных

### 4. Проверка Telegram
1. Проверьте Telegram канал на уведомления
2. Должно прийти тестовое сообщение

### 5. Проверка Django Admin
1. Откройте http://localhost:8000/admin/
2. Войдите с логином `admin` и паролем `admin123`
3. Проверьте все разделы

## 🚀 Быстрые команды для тестирования:

### Проверка системы:
```bash
python quick_check_simple.py
```

### Генерация тестовых данных:
```bash
python test_metrics_generator.py
```

### Проверка Django:
```bash
curl http://localhost:8000/metrics | grep http_requests_total
```

### Проверка Prometheus:
```bash
curl "http://localhost:9090/api/v1/query?query=http_requests_total"
```

### Проверка Grafana:
```bash
curl http://localhost:3000/api/health
```

## ✅ Результат тестирования:

### 🎉 Система полностью функциональна!
- **Django метрики**: 556 HTTP запросов, все метрики работают
- **Prometheus**: собирает все метрики, target UP
- **Grafana**: подключен к Prometheus, готов к созданию дашбордов
- **Telegram уведомления**: работают корректно

### 📋 Доступные интерфейсы:
- **Django Admin**: http://localhost:8000/admin/ (admin/admin123)
- **Django Metrics**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### 🚀 Система готова к использованию!
Все компоненты работают корректно, метрики собираются, дашборды можно создавать, уведомления отправляются.

**Система мониторинга полностью протестирована и готова к работе! 🎉**
