# 🚨 Система мониторинга мошеннических транзакций

## ✅ Полностью функциональная система с Email уведомлениями и CSV экспортом

### 🎯 **Основные возможности:**
- **Детекция мошеннических транзакций** с помощью правил и ML
- **Email уведомления** на ilya.shmarov13@mail.ru
- **Telegram уведомления** в канал
- **CSV экспорт** данных через веб-интерфейс и API
- **Мониторинг** через Prometheus и Grafana
- **Django Admin** для управления данными

## 🚀 **Быстрый старт:**

### 1. Запуск системы
```bash
# Запуск всех сервисов
docker-compose up -d

# Проверка статуса
docker-compose ps
```

### 2. Доступ к интерфейсам
- **Django Admin**: http://localhost:8000/admin/ (admin/admin123)
- **CSV Экспорт**: http://localhost:8000/export/
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### 3. Настройка Email уведомлений (Gmail App Password)
```bash
python setup_email_app_password.py
```

### 4. Тестирование Email уведомлений
```bash
python test_email_docker.py
```

### 5. Тестирование всей системы
```bash
python test_final_system_complete.py
```

## 📧 **Email уведомления:**

### Настройка:
- **Отправитель**: hakatonovh@gmail.com
- **Получатель**: ilya.shmarov13@mail.ru
- **SMTP**: smtp.gmail.com:587 (TLS)
- **⚠️ Требуется**: Gmail App Password (16 символов)
- **Настройка**: `python setup_email_app_password.py`

### Типы уведомлений:
1. **Уведомления о мошенничестве** - при обнаружении подозрительных транзакций
2. **Ежедневные сводки** - статистика по мошенничеству за день

## 📊 **CSV экспорт:**

### Веб-интерфейс:
- URL: http://localhost:8000/export/
- Фильтрация по датам и типу транзакций
- Экспорт только мошеннических транзакций
- Скачивание в CSV формате

### API экспорт:
```bash
# Все транзакции
curl "http://localhost:8000/api/export/transactions" > transactions.csv

# Только мошеннические
curl "http://localhost:8000/api/export/transactions?fraud_only=true" > fraud.csv

# JSON формат
curl "http://localhost:8000/api/export/transactions?format=json" > transactions.json
```

### Django Admin:
- Массовые действия для экспорта
- Выбор транзакций и экспорт в CSV
- Отправка уведомлений для выбранных транзакций

## 🔧 **Архитектура системы:**

### Компоненты:
- **Django** - веб-приложение и API
- **MySQL** - база данных
- **Redis** - кэширование и очереди
- **Prometheus** - сбор метрик
- **Grafana** - визуализация данных
- **Celery** - фоновые задачи

### Структура проекта:
```
app/
├── transactions/          # Модели и API транзакций
├── notifications/         # Email и Telegram уведомления
├── rules/                # Правила детекции мошенничества
├── monitoring/           # Метрики и мониторинг
└── api/                  # REST API
```

## 📈 **Мониторинг:**

### Prometheus метрики:
- `fraud_detection_transactions_total` - общее количество транзакций
- `fraud_detection_fraud_transactions_total` - количество мошеннических
- `http_requests_total` - HTTP запросы
- `http_request_duration_seconds` - время ответа

### Grafana дашборды:
- Предустановленные дашборды для мониторинга
- Графики по транзакциям и мошенничеству
- Алерты и уведомления

## 🛠️ **Управление данными:**

### Django Admin функции:
1. **Просмотр транзакций** - список, фильтрация, поиск
2. **Массовые действия**:
   - Экспорт выбранных транзакций в CSV
   - Экспорт только мошеннических транзакций в CSV
   - Отправка уведомлений для мошеннических транзакций
3. **Управление правилами** - создание и редактирование правил детекции
4. **Просмотр уведомлений** - история отправленных уведомлений

## 🔐 **Безопасность:**

### Настройки:
- Надежные пароли для всех сервисов
- TLS для Email уведомлений
- Защищенные API эндпоинты
- Логирование всех операций

## 📋 **Требования:**

### Системные:
- Docker и Docker Compose
- Python 3.11+
- MySQL 8.0
- Redis 7+

### Зависимости:
- Django 4.2
- Celery 5.3
- Prometheus Client
- PyMySQL
- Requests

## 🚨 **Устранение неполадок:**

### Проверка статуса:
```bash
# Статус контейнеров
docker-compose ps

# Логи Django
docker-compose logs web

# Тест системы
python test_final_system.py
```

### Частые проблемы:
1. **Email не отправляются** - проверьте настройки Gmail App Password
2. **CSV экспорт не работает** - проверьте доступность веб-интерфейса
3. **Prometheus пустой** - проверьте подключение к Django метрикам

## 📞 **Поддержка:**

### Логи и диагностика:
- Все логи доступны через `docker-compose logs`
- Метрики доступны в Prometheus
- Детальная диагностика через тестовые скрипты

### Контакты:
- Email: ilya.shmarov13@mail.ru
- Telegram: @your_telegram_username

---

## 🎉 **Система готова к использованию!**

Все компоненты настроены и протестированы. Email уведомления настроены на указанные адреса, CSV экспорт работает через веб-интерфейс и API, мониторинг активен.

**Начните с запуска `docker-compose up -d` и перейдите к http://localhost:8000/admin/**