# 📧 Настройка Email уведомлений для Gmail

## ⚠️ **ВАЖНО: Gmail требует App Password!**

Обычный пароль от Gmail не работает для SMTP. Нужно создать **App Password**.

### 🔐 **Как создать App Password для Gmail:**

1. **Войдите в Google Account**: https://myaccount.google.com/
2. **Перейдите в Security** (Безопасность)
3. **Включите 2-Step Verification** (если не включена)
4. **Найдите "App passwords"** (Пароли приложений)
5. **Создайте новый App Password**:
   - Выберите "Mail" или "Other"
   - Введите название: "Fraud Detection System"
   - Скопируйте сгенерированный пароль (16 символов)

### 🔧 **Обновление настроек:**

Замените пароль в `docker-compose.yml`:

```yaml
environment:
  - EMAIL_HOST_PASSWORD=ваш_app_password_здесь
```

### 📝 **Пример App Password:**
```
abcd efgh ijkl mnop
```
(без пробелов: `abcdefghijklmnop`)

### 🚀 **После обновления:**

1. Перезапустите контейнеры:
   ```bash
   docker-compose down
   docker-compose up -d
   ```

2. Протестируйте Email:
   ```bash
   python test_email_docker.py
   ```

### ✅ **Проверка:**

- Email должен приходить на: ilya.shmarov13@mail.ru
- Отправитель: hakatonovh@gmail.com
- Тема: "Fraud Alert" или "Daily Summary"

---

## 🔍 **Альтернативные SMTP сервисы:**

Если Gmail не подходит, можно использовать:

### Mailgun:
```yaml
EMAIL_HOST=smtp.mailgun.org
EMAIL_PORT=587
EMAIL_HOST_USER=your-mailgun-username
EMAIL_HOST_PASSWORD=your-mailgun-password
```

### SendGrid:
```yaml
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
```

### Yandex:
```yaml
EMAIL_HOST=smtp.yandex.ru
EMAIL_PORT=587
EMAIL_HOST_USER=your-yandex-email
EMAIL_HOST_PASSWORD=your-yandex-password
```
