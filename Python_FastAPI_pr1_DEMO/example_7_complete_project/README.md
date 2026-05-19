# Example 7: Complete project with linters and formatters

Полноценный проект FastAPI с настроенными линтерами, форматтерами и структурой проекта.

## Структура проекта

```
example_7_complete_project/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── logger.py
│   └── models.py
├── .black
├── .flake8
├── .isort.cfg
├── .pre-commit-config.yaml
├── pre-commit
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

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

## Настройка линтеров и форматтеров

### Запуск вручную

Форматирование с помощью Black:
```bash
black .
```

Проверка стиля с помощью Flake8:
```bash
flake8 .
```

Сортировка импортов с помощью isort:
```bash
isort .
```

Запуск всех проверок одной командой (bash script):
```bash
bash pre-commit
```

### Настройка Git hooks

Чтобы автоматически запускать проверки перед каждым коммитом:

```bash
pre-commit install
```

## Запуск приложения

```bash
uvicorn app.main:app --reload
```

## Проверка

### Через браузер

Откройте в браузере:
- http://localhost:8000 - корневой эндпоинт
- http://localhost:8000/db - информация о базе данных
- http://localhost:8000/docs - интерактивная документация

### Через Swagger UI

В документации (http://localhost:8000/docs) попробуйте отправить POST-запрос на `/user`:

```json
{
  "username": "Artur",
  "message": "I am Spider-man!"
}
```

### Через командную строку (curl)

**GET запрос к корневому эндпоинту:**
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

**GET запрос к /db эндпоинту:**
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

**POST запрос к /user эндпоинту:**
```bash
curl -X POST http://localhost:8000/user -H "Content-Type: application/json" -d "{\"username\":\"Artur\",\"message\":\"I am Spider-man!\"}"
```

Ожидаемый ответ:
```json
{"username":"Artur","message":"I am Spider-man!"}
```

В консоли появится лог:
```
2024-XX-XX XX:XX:XX - my_app - INFO - Creating user: Artur
Мы получили от юзера Artur такое сообщение: I am Spider-man!
```

**Для Windows PowerShell:**
```powershell
Invoke-WebRequest -Uri http://localhost:8000/user -Method POST -ContentType "application/json" -Body '{"username":"Artur","message":"I am Spider-man!"}'
```

## Особенности

- ✅ Структурированная организация кода
- ✅ Конфигурация через переменные окружения
- ✅ Настроенное логирование
- ✅ Валидация данных с Pydantic
- ✅ Автоматическое форматирование кода (Black)
- ✅ Проверка стиля кода (Flake8)
- ✅ Сортировка импортов (isort)
- ✅ Pre-commit hooks для автоматических проверок
