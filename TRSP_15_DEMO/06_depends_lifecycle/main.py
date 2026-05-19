import uuid
from functools import lru_cache
from fastapi import FastAPI, Depends

app = FastAPI()


def get_request_id():
    # вызывается заново при каждом запросе — новый uuid каждый раз
    return str(uuid.uuid4())


@lru_cache()
def get_config():
    # вызывается один раз, результат кэшируется на всё время жизни приложения
    print("загрузка конфига...")
    return {"db_url": "sqlite:///:memory:", "debug": True}


@app.get("/request/")
def read_request(request_id: str = Depends(get_request_id)):
    return {"request_id": request_id}


@app.get("/config/")
def read_config(config: dict = Depends(get_config)):
    return config
