from fastapi import FastAPI, Depends

app = FastAPI()

fake_database = {
    1: {"id": 1, "name": "Иван Петров"},
    2: {"id": 2, "name": "Мария Сидорова"},
}


def get_database():
    return fake_database


@app.get("/users/")
def get_all_users(database: dict = Depends(get_database)):
    return list(database.values())


@app.get("/users/{user_id}")
def get_user(user_id: int, database: dict = Depends(get_database)):
    if user_id in database:
        return database[user_id]
    return {"message": "пользователь не найден"}


# переопределяем зависимость — например для тестирования или другого окружения
def override_get_database():
    return {1: {"id": 1, "name": "Тестовый пользователь"}}


app.dependency_overrides[get_database] = override_get_database
