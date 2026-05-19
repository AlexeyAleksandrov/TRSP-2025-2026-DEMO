# 08 — middleware

Два middleware:

- `log_requests` — печатает в консоль до и после обработки запроса, видно порядок выполнения
- `add_process_time_header` — добавляет заголовок `X-Process-Time` с временем обработки

После запроса к `/` или `/slow` посмотрите вкладку **Headers** в ответе PyCharm HTTP Client.

## запуск

```
uvicorn main:app --reload
```

- `http://localhost:8000/docs`
