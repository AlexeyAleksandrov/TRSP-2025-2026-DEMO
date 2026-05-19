# 09 — CORS middleware

Подключение `CORSMiddleware` для разрешения cross-origin запросов от браузера.

В текущем примере разрешены все источники (`"*"`). В продакшене следует перечислить конкретные домены.

В `requests.http` есть preflight `OPTIONS`-запрос — именно такой запрос браузер отправляет автоматически перед cross-origin запросом. Посмотрите на заголовки ответа: там будут `Access-Control-Allow-*`.

## запуск

```
uvicorn main:app --reload
```

- `http://localhost:8000/docs`
