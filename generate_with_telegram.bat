@echo off
echo 🎲 ГЕНЕРАТОР ТРАНЗАКЦИЙ С TELEGRAM УВЕДОМЛЕНИЯМИ
echo ================================================
echo.

echo Проверка Docker контейнеров...
docker-compose ps | findstr "web"
if %errorlevel% neq 0 (
    echo ❌ Docker контейнеры не запущены!
    echo 🚀 Запуск Docker контейнеров...
    docker-compose up -d
    if %errorlevel% neq 0 (
        echo ❌ Ошибка запуска Docker контейнеров!
        pause
        exit /b 1
    )
    echo ✅ Docker контейнеры запущены
    echo ⏳ Ожидание готовности сервисов...
    timeout /t 30 /nobreak >nul
) else (
    echo ✅ Docker контейнеры уже запущены
)

echo.
echo Копирование генератора в Docker контейнер...
docker-compose cp generate_with_telegram.py web:/app/generate_with_telegram.py
if %errorlevel% neq 0 (
    echo ❌ Ошибка копирования файла в контейнер
    pause
    exit /b 1
)

echo ✅ Файл скопирован в контейнер
echo.

echo 🎲 Запуск генератора транзакций с Telegram уведомлениями...
docker-compose exec -T web python generate_with_telegram.py

echo.
echo ✅ ГОТОВО! Транзакции созданы и уведомления отправлены
echo.
echo 🌐 Откройте в браузере:
echo    - Django Admin: http://localhost:8000/admin/
echo    - CSV Экспорт: http://localhost:8000/export/
echo.
echo 📱 Проверьте Telegram канал на наличие уведомлений о мошенничестве!
echo.
pause