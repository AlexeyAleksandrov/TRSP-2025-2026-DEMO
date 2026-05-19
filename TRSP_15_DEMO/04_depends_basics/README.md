# 04 — основы Depends

Базовые примеры внедрения зависимостей через `Depends`: функция зависимости вызывается автоматически и её результат передаётся в обработчик маршрута.

## запуск

```
uvicorn main:app --reload
```

- `http://localhost:8000/users/me`
- `http://localhost:8000/users/`
- `http://localhost:8000/users/{id}`
- `http://localhost:8000/docs`
