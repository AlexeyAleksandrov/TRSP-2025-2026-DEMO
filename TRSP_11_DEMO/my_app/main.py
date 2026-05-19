from fastapi import FastAPI, HTTPException
from typing import Dict, List, Optional

app = FastAPI()


# Блок 1: простой эндпоинт для базового тестирования
# корневой эндпоинт для проверки работоспособности API
@app.get("/")
def read_root():
    return {"message": "Welcome to FastAPI Testing Demo"}


# вычисляет сумму двух чисел
@app.get("/sum/")
def calculate_sum(a: int, b: int):
    return {"result": a + b}


# Блок 2: эндпоинты для тестирования внешних зависимостей
# получает данные пользователя из базы данных
# в реальном приложении здесь была бы работа с БД
@app.get("/users/{user_id}")
def get_user(user_id: int):
    from my_app.database import get_user_from_db
    user = get_user_from_db(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# создает нового пользователя в базе данных
@app.post("/users/")
def create_user(name: str, email: str):
    from my_app.database import save_user_to_db
    user_data = {"name": name, "email": email}
    user_id = save_user_to_db(user_data)
    return {"id": user_id, **user_data}


# получает данные о погоде из внешнего API
@app.get("/weather/")
def get_weather(city: str):
    from my_app.external_api import fetch_weather_data
    weather_data = fetch_weather_data(city)
    if not weather_data:
        raise HTTPException(status_code=404, detail="Weather data not found")
    return weather_data


# Блок 3: эндпоинт с кешированием для тестирования вызовов
_cache: Dict[str, any] = {}


# получает данные с использованием кеширования
# позволяет тестировать, что функция не вызывается повторно
@app.get("/cached-data/{key}")
def get_cached_data(key: str):
    from my_app.external_api import fetch_expensive_data
    
    if key in _cache:
        return {"data": _cache[key], "from_cache": True}
    
    data = fetch_expensive_data(key)
    _cache[key] = data
    return {"data": data, "from_cache": False}


# очищает кеш
@app.delete("/cache/")
def clear_cache():
    global _cache
    _cache = {}
    return {"message": "Cache cleared"}
