# Example 4: Pydantic models with POST endpoint

Приложение FastAPI с использованием Pydantic моделей для валидации данных.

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

### Через Swagger UI

1. Откройте http://localhost:8000/docs
2. Попробуйте отправить POST-запрос с корректными данными:
   ```json
   {
     "username": "Artur",
     "message": "I am Spider-man!"
   }
   ```

3. Попробуйте отправить некорректные данные для проверки валидации:
   - Отсутствие обязательного поля:
     ```json
     {
       "username": "rustam"
     }
     ```
   - Неправильный тип данных:
     ```json
     {
       "username": "stas_norman",
       "message": false
     }
     ```

### Через командную строку (curl)

**POST запрос с корректными данными:**
```bash
curl -X POST http://localhost:8000/ -H "Content-Type: application/json" -d "{\"username\":\"Artur\",\"message\":\"I am Spider-man!\"}"
```

Ожидаемый ответ:
```json
{"username":"Artur","message":"I am Spider-man!"}
```

**POST запрос с отсутствующим полем (вызовет ошибку валидации):**
```bash
curl -X POST http://localhost:8000/ -H "Content-Type: application/json" -d "{\"username\":\"rustam\"}"
```

Ожидаемый ответ (ошибка):
```json
{"detail":[{"type":"missing","loc":["body","message"],"msg":"Field required",...}]}
```

**POST запрос с неправильным типом данных (вызовет ошибку валидации):**
```bash
curl -X POST http://localhost:8000/ -H "Content-Type: application/json" -d "{\"username\":\"stas_norman\",\"message\":false}"
```

**Для Windows PowerShell используйте:**
```powershell
curl.exe -X POST http://localhost:8000/ -H "Content-Type: application/json" -d '{\"username\":\"Artur\",\"message\":\"I am Spider-man!\"}'
```

Или используйте `Invoke-WebRequest`:
```powershell
Invoke-WebRequest -Uri http://localhost:8000/ -Method POST -ContentType "application/json" -Body '{"username":"Artur","message":"I am Spider-man!"}'
```
