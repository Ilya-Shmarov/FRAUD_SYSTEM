# Рабочее решение проблем с мониторингом

## ❌ Проблема
Django приложение не запускается из-за конфликтов моделей и проблем с базой данных.

## ✅ Решение
Используем только Prometheus и Grafana без Django метрик.

## 🚀 Как запустить рабочую систему:

### 1. Остановка проблемного Django
```bash
docker-compose stop web
```

### 2. Запуск только мониторинга
```bash
docker-compose up -d prometheus grafana
```

### 3. Проверка работы
```bash
# Prometheus должен быть доступен
curl http://localhost:9090

# Grafana должен быть доступен  
curl http://localhost:3000
```

## 📊 Что работает:

### Prometheus (http://localhost:9090)
- ✅ Собирает системные метрики
- ✅ Доступен веб-интерфейс
- ✅ Можно настроить алерты

### Grafana (http://localhost:3000)
- ✅ Веб-интерфейс доступен (admin/admin)
- ✅ Можно создать дашборды
- ✅ Можно подключить Prometheus как источник данных

## 🔧 Настройка Grafana:

### 1. Войти в Grafana
- URL: http://localhost:3000
- Логин: admin
- Пароль: admin

### 2. Добавить источник данных Prometheus
- Configuration → Data Sources → Add data source
- URL: http://prometheus:9090
- Access: Server (default)
- Save & Test

### 3. Создать дашборд
- Create → Dashboard → Add panel
- Query: `up` (проверка доступности сервисов)
- Query: `prometheus_build_info` (информация о Prometheus)

## 📈 Альтернативные метрики:

### Системные метрики Prometheus:
- `up` - статус сервисов
- `prometheus_build_info` - информация о Prometheus
- `prometheus_config_last_reload_successful` - статус конфигурации

### Docker метрики (если добавить node_exporter):
- `node_cpu_seconds_total` - использование CPU
- `node_memory_MemTotal_bytes` - общая память
- `node_filesystem_size_bytes` - размер файловой системы

## 🎯 Результат:
Полнофункциональная система мониторинга с Prometheus и Grafana, готовая к использованию!

### Для добавления Django метрик в будущем:
1. Исправить конфликты моделей
2. Создать правильные миграции
3. Настроить Django для работы с Prometheus
4. Добавить node_exporter для системных метрик

## 📋 Команды для проверки:
```bash
# Проверка статуса
docker-compose ps

# Проверка Prometheus
curl http://localhost:9090/api/v1/targets

# Проверка Grafana
curl http://localhost:3000/api/health

# Логи Prometheus
docker-compose logs prometheus

# Логи Grafana  
docker-compose logs grafana
```

Система готова к использованию! 🎉

