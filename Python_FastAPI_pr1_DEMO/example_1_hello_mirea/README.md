# Example 1: Basic Hello MIREA app

Базовое приложение FastAPI с одним маршрутом.

## Настройка виртуального окружения

### Windows

1. Создайте виртуальное окружение:
```bash
python -m venv venv
```

2. Активируйте виртуальное окружение:
   - В командной строке:
   ```bash
   venv\Scripts\activate
   ```
   - В PowerShell:
   ```bash
   .\venv\Scripts\Activate.ps1
   ```

### macOS/Linux

1. Создайте виртуальное окружение:
```bash
python3 -m venv venv
```

2. Активируйте виртуальное окружение:
```bash
source venv/bin/activate
```

## Установка зависимостей

После активации виртуального окружения установите зависимости:

```bash
pip install -r requirements.txt
```

## Запуск приложения

```bash
uvicorn main:app --reload
```

## Проверка

### Через браузер

Откройте в браузере:
- http://localhost:8000 - базовый эндпоинт
- http://localhost:8000/docs - интерактивная документация Swagger UI
- http://localhost:8000/redoc - альтернативная документация

### Через командную строку (curl)

**GET запрос к корневому эндпоинту:**
```bash
curl http://localhost:8000/
```

Ожидаемый ответ:
```json
{"message":"Hello MIREA!"}
```
