# Example 5: Configuration with environment variables

Приложение FastAPI с использованием переменных окружения и dataclasses для конфигурации.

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

Файл `.env` уже создан с примерными настройками. Вы можете изменить его по необходимости:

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
- http://localhost:8000 - корневой эндпоинт
- http://localhost:8000/config - просмотр загруженной конфигурации
- http://localhost:8000/docs - интерактивная документация

### Через командную строку (curl)

**GET запрос к корневому эндпоинту:**
```bash
curl http://localhost:8000/
```

Ожидаемый ответ:
```json
{"message":"Hello, MIREA!"}
```

**GET запрос для просмотра конфигурации:**
```bash
curl http://localhost:8000/config
```

Ожидаемый ответ:
```json
{
  "debug":true,
  "secret_key":"myse...",
  "database_url":"postgresql://user:password@localhost/mydatabase"
}
```
