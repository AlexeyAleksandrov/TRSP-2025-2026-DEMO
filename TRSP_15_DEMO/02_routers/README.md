# 02 — APIRouter

Разбивка маршрутов по отдельным файлам через `APIRouter`.
Оба роутера объявляют `/info`, но подключаются с разными префиксами.

## запуск

```
uvicorn main:app --reload
```

- `http://localhost:8000/` — главная
- `http://localhost:8000/electronics/info`
- `http://localhost:8000/gadgets/info`
- `http://localhost:8000/docs` — документация
