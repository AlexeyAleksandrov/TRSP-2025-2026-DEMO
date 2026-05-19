# Example 2: App with multiple routes

Приложение FastAPI с несколькими маршрутами.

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
- http://localhost:8000 - корневой эндпоинт
- http://localhost:8000/custom - кастомное сообщение
- http://localhost:8000/docs - интерактивная документация

### Через командную строку (curl)

**GET запрос к корневому эндпоинту:**
```bash
curl http://localhost:8000/
```

Ожидаемый ответ:
```json
{"message":"Hello, World!"}
```

**GET запрос к /custom эндпоинту:**
```bash
curl http://localhost:8000/custom
```

Ожидаемый ответ:
```json
{"message":"This is a custom message!"}
```
