# ТРСП 2025-2026: Демонстрационные проекты практических занятий

Демонстрационные материалы по дисциплине **"Технологии разработки серверных приложений" (ТРСП)**  
Преподаватель: **Александров Алексей Сергеевич**  
Кафедра индустриального программирования, РТУ МИРЭА

---

## 📚 Список практических занятий

| № | Тема | Папка | Краткое описание |
|---|------|-------|------------------|
| 1 | Введение в FastAPI | `Python_FastAPI_pr1_DEMO/` | Базовые примеры: маршруты, Pydantic, логирование, структура проекта (7 примеров от simple к complete) |
| 3 | Обработка запросов | `TRSP_03_DEMO/` | Path/Query параметры, формы, загрузка файлов |
| 5 | Асинхронность, типы, cookies | `TRSP_05_DEMO/` | Async/await, response models, cookies и заголовки |
| 6 | Аутентификация | `TRSP_06_DEMO/` | Базовая аутентификация, OAuth2, JWT токены |
| 7 | Роли и разрешения | `TRSP_07_DEMO/` | RBAC, контроль доступа, permissions |
| 8 | Работа с базой данных | `TRSP_08_DEMO/` | SQLAlchemy, модели, CRUD операции |
| 9 | Миграции и CRUD | `TRSP_09_DEMO/` | Alembic миграции, полноценный CRUD |
| 10 | Обработка ошибок | `TRSP_10_DEMO/` | Exception handlers, custom exceptions |
| 11 | Тестирование | `TRSP_11_DEMO/` | Pytest, TestClient, фикстуры |
| 12 | Интеграционное тестирование | `TRSP_12_DEMO/` | Интеграция с внешними сервисами |
| 13 | Деплоймент | `TRSP_13_DEMO/` | Docker, production-конфигурация |
| 14 | WebSocket | `TRSP_14_DEMO/` | WebSocket соединения, чат, SSE (7 примеров) |
| 15 | Зависимости и архитектура | `TRSP_15_DEMO/` | Dependency Injection, middleware, CORS, роутеры (10 примеров) |
| КР2 | Контрольная работа 2 | `TRSP_KR2_DEMO/` | Материалы для второй контрольной работы |
| - | WSL Конфигурация | `WSLConfig/` | Настройка WSL для разработки |

---

## 🚀 Быстрый старт

### Требования

- Python 3.8+
- pip или pipenv

### Запуск любого примера

```bash
# 1. Перейдите в папку нужной практики
cd TRSP_03_DEMO

# 2. Создайте виртуальное окружение
python -m venv .venv

# 3. Активируйте окружение
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Windows (cmd):
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 4. Установите зависимости
pip install -r requirements.txt

# 5. Запустите приложение
uvicorn main:app --reload
```

### Проверка работы

После запуска откройте в браузере:
- `http://localhost:8000` — основное приложение
- `http://localhost:8000/docs` — Swagger UI (интерактивная документация)
- `http://localhost:8000/redoc` — ReDoc (альтернативная документация)

---

## 📖 Документация

Каждая папка практики содержит:
- **FAPI\*_*.md** — методические указания и теоретический материал
- **main.py** — основной код приложения
- **requirements.txt** — зависимости
- **example_\*/** — подпапки с дополнительными примерами (где применимо)
- **README.md** — описание конкретной практики

---

## 🗂️ Структура репозитория

```
TRSP_2025_2026_Aleksandrov_A_S_DEMO/
├── Python_FastAPI_pr1_DEMO/          # Практика 1: Введение
│   ├── example_1_hello_mirea/
│   ├── example_2_multiple_routes/
│   ├── example_3_pydantic_demo/
│   ├── example_4_pydantic_validation/
│   ├── example_5_environment_config/
│   ├── example_6_logging/
│   ├── example_7_complete_project/
│   ├── FAPI1_Introduction.md
│   └── README.md
├── TRSP_03_DEMO/                       # Практика 3: Запросы
├── TRSP_05_DEMO/                       # Практика 5: Асинхронность
├── TRSP_06_DEMO/                       # Практика 6: Аутентификация
├── TRSP_07_DEMO/                       # Практика 7: Роли
├── TRSP_08_DEMO/                       # Практика 8: БД
├── TRSP_09_DEMO/                       # Практика 9: Миграции
├── TRSP_10_DEMO/                       # Практика 10: Ошибки
├── TRSP_11_DEMO/                       # Практика 11: Тестирование
├── TRSP_12_DEMO/                       # Практика 12: Интеграция
├── TRSP_13_DEMO/                       # Практика 13: Деплоймент
├── TRSP_14_DEMO/                       # Практика 14: WebSocket
│   ├── example_1_echo/
│   ├── example_2_testing/
│   ├── example_3_params/
│   ├── example_4_chat/
│   ├── example_5_files/
│   ├── example_6_full_chat/
│   └── example_7_sse/
├── TRSP_15_DEMO/                       # Практика 15: DI и архитектура
│   ├── 01_sub_apps/
│   ├── 02_routers/
│   ├── 03_di_concept/
│   ├── 04_depends_basics/
│   ├── 05_depends_levels/
│   ├── 06_depends_lifecycle/
│   ├── 07_dependency_overrides/
│   ├── 08_middleware/
│   ├── 09_cors/
│   └── 10_nested_models/
├── TRSP_KR2_DEMO/                      # Контрольная работа 2
├── WSLConfig/                          # Настройка WSL
├── .gitignore                          # Глобальный .gitignore
└── README.md                           # Этот файл
```

---

## 🛠️ Основные технологии

- **FastAPI** — современный веб-фреймворк для создания API
- **Pydantic** — валидация данных и сериализация
- **Uvicorn** — ASGI сервер
- **SQLAlchemy** — ORM для работы с БД
- **Alembic** — миграции базы данных
- **Pytest** — тестирование
- **WebSocket** — двусторонняя связь клиент-сервер
- **Docker** — контейнеризация

---

## 👨‍🏫 Для студентов

1. Рекомендуется проходить практики **последовательно** — каждая следующая опирается на предыдущие
2. Перед началом изучите соответствующий `FAPI*_*.md` файл в папке практики
3. Для тестирования API используйте:
   - Swagger UI (`/docs`) — интерактивная документация
   - curl/HTTP-клиенты (VS Code REST Client, Postman)
4. Все примеры содержат `README.md` с пояснениями

---

## 📝 Лицензия

Материалы созданы в образовательных целях для студентов РТУ МИРЭА.

---

## 🤝 Контакты

**Преподаватель:** Александров Алексей Сергеевич  
**Кафедра:** Индустриального программирования  
**Университет:** РТУ МИРЭА

---

*Учебный год 2025-2026*
