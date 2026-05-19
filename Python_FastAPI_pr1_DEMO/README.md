# FastAPI Практические Примеры

Набор практических примеров для изучения FastAPI от базового уровня до production-ready проекта.

## 📚 О проекте

Этот репозиторий содержит 7 пошаговых примеров для практической работы по FastAPI, организованных в хронологическом порядке от простого к сложному.

## 🗂️ Структура примеров

1. **[example_1_hello_mirea](./example_1_hello_mirea/)** — Базовое приложение "Hello MIREA"
2. **[example_2_multiple_routes](./example_2_multiple_routes/)** — Приложение с несколькими маршрутами
3. **[example_3_pydantic_demo](./example_3_pydantic_demo/)** — Демонстрация Pydantic (без FastAPI)
4. **[example_4_pydantic_validation](./example_4_pydantic_validation/)** — Интеграция Pydantic с FastAPI
5. **[example_5_environment_config](./example_5_environment_config/)** — Конфигурация через переменные окружения
6. **[example_6_logging](./example_6_logging/)** — Настройка логирования
7. **[example_7_complete_project](./example_7_complete_project/)** — Полный проект с линтерами и форматтерами

## 🚀 Быстрый старт

### Требования

- Python 3.8+
- pip

### Запуск любого примера

```bash
# 1. Перейдите в папку примера
cd example_1_hello_mirea

# 2. Создайте виртуальное окружение
python -m venv venv

# 3. Активируйте виртуальное окружение
# Windows (cmd):
venv\Scripts\activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# 4. Установите зависимости
pip install -r requirements.txt

# 5. Запустите приложение
uvicorn main:app --reload
```

### Проверка работы

После запуска откройте в браузере:
- http://localhost:8000 — основное приложение
- http://localhost:8000/docs — интерактивная документация Swagger UI
- http://localhost:8000/redoc — альтернативная документация ReDoc

## 📖 Документация

Подробное описание каждого примера с инструкциями по запуску и тестированию находится в файле [EXAMPLES_README.md](./EXAMPLES_README.md).

Теоретический материал и пояснения находятся в файле [FAPI1_Introduction.md](./FAPI1_Introduction.md).

## 🧪 Тестирование через командную строку

Каждый пример содержит команды `curl` для тестирования API из командной строки. Например:

```bash
# GET запрос
curl http://localhost:8000/

# POST запрос
curl -X POST http://localhost:8000/user \
  -H "Content-Type: application/json" \
  -d '{"username":"test","message":"Hello!"}'
```

## 🛠️ Технологии

- **FastAPI** — современный веб-фреймворк для создания API
- **Pydantic** — валидация данных и управление настройками
- **Uvicorn** — ASGI сервер
- **Environs** — работа с переменными окружения
- **Black, Flake8, isort** — линтеры и форматтеры кода (в Example 7)

## 📝 Прогрессия обучения

### Базовый уровень (Examples 1-2)
- Создание первого FastAPI приложения
- Определение маршрутов
- Автоматическая документация

### Средний уровень (Examples 3-4)
- Работа с Pydantic моделями
- Валидация входных данных
- Обработка POST запросов

### Продвинутый уровень (Examples 5-7)
- Конфигурация через .env файлы
- Настройка логирования
- Структурирование проекта
- Линтеры и форматтеры
- Pre-commit hooks

## 👨‍🏫 Для преподавателей

Рекомендуется проходить примеры последовательно, так как каждый следующий опирается на концепции предыдущих.

Каждый пример содержит:
- ✅ Готовый к запуску код
- ✅ Подробные инструкции в README
- ✅ Примеры curl команд для тестирования
- ✅ Пояснения ожидаемого результата

## 📜 Лицензия

Этот проект создан в образовательных целях для студентов МИРЭА.

## 🤝 Контакты

Если у вас возникли вопросы по примерам, обращайтесь к преподавателю курса.
