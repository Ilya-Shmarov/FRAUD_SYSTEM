# 🎯 РУКОВОДСТВО ПО РУЧНОМУ ЗАПУСКУ ДЕМОНСТРАЦИИ СИСТЕМЫ ОБНАРУЖЕНИЯ МОШЕННИЧЕСТВА

## 🚀 БЫСТРЫЙ СТАРТ

### 1. Запуск системы
```bash
# Запуск всех сервисов
docker compose up -d

# Проверка статуса
docker compose ps
```

### 2. Проверка работоспособности
```bash
# Проверка всех компонентов
./health_check.sh

# Или вручную:
docker compose exec web python check_db.py
```

## 📊 ДЕМОНСТРАЦИЯ СИСТЕМЫ

### Шаг 1: Просмотр текущих данных
```bash
# Показать все транзакции и анализ
docker compose exec web python demo_system.py

# Показать руководство по просмотру
docker compose exec web python view_transactions_guide.py
```

### Шаг 2: Создание новых тестовых транзакций
```bash
# Создать новые тестовые транзакции
docker compose exec web python create_test_transactions.py
```

### Шаг 3: Просмотр в админ-панели
1. Откройте браузер: http://localhost:8000/admin
2. Логин: `admin`, Пароль: `admin`
3. Перейдите в раздел "TRANSACTIONS → Transactions"
4. Просмотрите все транзакции и их статусы

### Шаг 4: Мониторинг в Prometheus
1. Откройте: http://localhost:9090
2. Перейдите в "Status → Targets" - убедитесь, что django target UP
3. В "Graph" введите запросы:
   - `fraud_detection_transactions_total`
   - `fraud_detection_fraud_transactions_total`
   - `fraud_detection_processed_transactions_total`

### Шаг 5: Дашборды в Grafana
1. Откройте: http://localhost:3000
2. Логин: `admin`, Пароль: `admin`
3. Создайте новый дашборд
4. Добавьте панели с метриками `fraud_detection_*`

## 🔧 КОМАНДЫ ДЛЯ ДЕМОНСТРАЦИИ

### Основные команды
```bash
# Показать статус системы
docker compose ps

# Показать логи веб-сервиса
docker compose logs web --tail=20

# Проверить базу данных
docker compose exec web python check_db.py

# Показать демонстрацию
docker compose exec web python demo_system.py

# Создать новые тестовые данные
docker compose exec web python create_test_transactions.py
```

### Команды для мониторинга
```bash
# Проверить метрики
docker compose exec web python -c "import requests; print(requests.get('http://localhost:8000/metrics').text[:500])"

# Проверить Redis
docker compose exec redis redis-cli ping

# Проверить MySQL
docker compose exec db mysql -u user -ppassword -e "SELECT COUNT(*) FROM fraud_detection.transactions;"
```

## 📱 ИНТЕРФЕЙСЫ ДЛЯ ДЕМОНСТРАЦИИ

| Интерфейс | URL | Логин/Пароль | Описание |
|-----------|-----|--------------|----------|
| **Django Admin** | http://localhost:8000/admin | admin/admin | Основной интерфейс для просмотра транзакций |
| **API** | http://localhost:8000/api/transactions | - | REST API для отправки транзакций |
| **Метрики** | http://localhost:8000/metrics | - | Prometheus метрики |
| **Prometheus** | http://localhost:9090 | - | Мониторинг и запросы |
| **Grafana** | http://localhost:3000 | admin/admin | Дашборды и визуализация |

## 🎭 СЦЕНАРИИ ДЕМОНСТРАЦИИ

### Сценарий 1: "Быстрый обзор системы"
1. Запустите: `docker compose exec web python demo_system.py`
2. Покажите админ-панель: http://localhost:8000/admin
3. Покажите метрики: http://localhost:8000/metrics

### Сценарий 2: "Детальный анализ мошенничества"
1. Покажите транзакции в админ-панели
2. Объясните правила обнаружения мошенничества
3. Покажите логи выполнения правил
4. Демонстрируйте метрики в Prometheus

### Сценарий 3: "Мониторинг в реальном времени"
1. Откройте Prometheus: http://localhost:9090
2. Покажите запросы метрик
3. Откройте Grafana: http://localhost:3000
4. Создайте дашборд с метриками

### Сценарий 4: "Создание новых данных"
1. Запустите: `docker compose exec web python create_test_transactions.py`
2. Покажите новые транзакции в админ-панели
3. Объясните, как система анализирует новые данные

## 🚨 ОБНАРУЖЕНИЕ МОШЕННИЧЕСТВА

### Типы мошеннических транзакций в системе:
1. **Крупные суммы** (> 100,000 руб.) - срабатывает правило "High Amount Threshold"
2. **Множественные мелкие транзакции** - срабатывает правило "Multiple Small Transactions"
3. **Высокая оценка риска ML** (> 0.7) - срабатывает правило "ML Fraud Detection"
4. **Ночные крупные транзакции** - срабатывает правило "Night High Amount"

### Как определить мошенничество:
- **Статус транзакции:** `fraud` (заблокирована)
- **Поле is_fraud:** `True`
- **Оценка риска:** `fraud_score > 0.7`
- **Логи правил:** сработавшие правила в RuleExecutionLog

## 🔄 ПЕРЕЗАПУСК СИСТЕМЫ

```bash
# Полный перезапуск
docker compose down
docker compose up -d

# Перезапуск конкретного сервиса
docker compose restart web
docker compose restart prometheus
docker compose restart grafana

# Пересоздание контейнеров
docker compose down
docker compose build
docker compose up -d
```

## 📋 ЧЕКЛИСТ ДЛЯ ДЕМОНСТРАЦИИ

- [ ] Все сервисы запущены (`docker compose ps`)
- [ ] Веб-сервис отвечает (http://localhost:8000/admin)
- [ ] База данных содержит тестовые данные
- [ ] Prometheus собирает метрики (http://localhost:9090)
- [ ] Grafana доступна (http://localhost:3000)
- [ ] API работает (http://localhost:8000/api/transactions)
- [ ] Метрики обновляются (http://localhost:8000/metrics)

## 🆘 РЕШЕНИЕ ПРОБЛЕМ

### Если сервисы не запускаются:
```bash
# Проверить логи
docker compose logs

# Перезапустить все
docker compose restart

# Пересоздать контейнеры
docker compose down && docker compose up -d
```

### Если нет данных в базе:
```bash
# Создать тестовые данные
docker compose exec web python create_test_transactions.py
```

### Если метрики не отображаются:
```bash
# Проверить метрики
docker compose exec web python -c "import requests; print(requests.get('http://localhost:8000/metrics').text[:200])"

# Перезапустить Prometheus
docker compose restart prometheus
```

---

**🎯 Система готова к демонстрации! Используйте этот гайд для успешной презентации.**




