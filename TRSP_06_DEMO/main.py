from fastapi import Depends, FastAPI

from db import USERS_DATA, get_user
from models import User
from security import create_jwt_token, get_user_from_token


app = FastAPI(title="FastAPI Advanced Protection Demo")


@app.get("/", summary="Service info")
async def read_root():
    return {
        "message": "FastAPI advanced auth example",
        "login": "/login",
        "me": "/about_me",
    }


@app.post(
    "/login",
    summary="Получить JWT токен",
    response_description="Возвращает access token",
)
async def login(user_in: User):
    for user in USERS_DATA:
        if user.get("username") == user_in.username and user.get("password") == user_in.password:
            token = create_jwt_token({"sub": user_in.username})
            return {"access_token": token, "token_type": "bearer"}
    return {"error": "Invalid credentials"}


@app.get(
    "/about_me",
    summary="Защищённый маршрут",
    description="Требует заголовок Authorization: Bearer <token>",
)
async def about_me(current_user: str = Depends(get_user_from_token)):
    user = get_user(current_user)
    if user:
        return user
    return {"error": "User not found"}
