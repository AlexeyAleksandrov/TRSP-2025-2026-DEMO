import time
from fastapi import FastAPI, Request

app = FastAPI()


@app.middleware("http")
async def log_requests(request: Request, call_next):
    print("middleware: запрос получен")
    response = await call_next(request)
    print("middleware: ответ готов, возвращаем клиенту")
    return response


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    # добавляем кастомный заголовок с временем обработки запроса
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.get("/")
def index():
    print("обработчик маршрута /")
    return {"message": "привет"}


@app.get("/slow")
async def slow_endpoint():
    # имитация долгой обработки
    time.sleep(0.5)
    return {"message": "медленный ответ"}
