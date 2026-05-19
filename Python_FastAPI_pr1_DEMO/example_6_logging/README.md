# Example 6: Logging setup

Приложение FastAPI с настроенным логированием.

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

## Файл .env

Файл `.env` уже создан с примерными настройками:

```
DATABASE_URL=postgresql://user:password@localhost/mydatabase
SECRET_KEY=mysecretkey
DEBUG=True
```

## Запуск приложения

```bash
uvicorn app.main:app --reload
```

## Проверка

### Через браузер

Откройте в браузере:
- http://localhost:8000 - корневой эндпоинт (создаст INFO лог)
- http://localhost:8000/db - информация о базе данных (создаст INFO лог)
- http://localhost:8000/error - тестовая ошибка (создаст ERROR лог)
- http://localhost:8000/docs - интерактивная документация

### Через командную строку (curl)

**GET запрос к корневому эндпоинту (создаст INFO лог):**
```bash
curl http://localhost:8000/
```

Ожидаемый ответ:
```json
{"message":"Hello, MIREA!"}
```

В консоли появится лог:
```
2024-XX-XX XX:XX:XX - my_app - INFO - Handling request to root endpoint
```

**GET запрос к /db эндпоинту (создаст INFO лог с информацией о БД):**
```bash
curl http://localhost:8000/db
```

Ожидаемый ответ:
```json
{"database_url":"postgresql://user:password@localhost/mydatabase"}
```

В консоли появится лог:
```
2024-XX-XX XX:XX:XX - my_app - INFO - Connecting to database: postgresql://user:password@localhost/mydatabase
```

**GET запрос к /error эндпоинту (создаст ERROR лог):**
```bash
curl http://localhost:8000/error
```

Ожидаемый ответ:
```json
{"error":"This is a test error endpoint"}
```

В консоли появится лог:
```
2024-XX-XX XX:XX:XX - my_app - ERROR - This is a test error!
```

**Обратите внимание** на логи в консоли при обращении к различным эндпоинтам.
