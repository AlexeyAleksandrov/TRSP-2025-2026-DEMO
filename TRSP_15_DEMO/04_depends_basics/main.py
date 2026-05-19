from fastapi import FastAPI, Depends

app = FastAPI()

fake_database = {
    1: {"id": 1, "name": "Иван Петров"},
    2: {"id": 2, "name": "Мария Сидорова"},
}


def get_current_user():
    return {"username": "johndoe"}


def get_database():
    return fake_database


@app.get("/users/me")
def read_current_user(current_user: dict = Depends(get_current_user)):
    return current_user


@app.get("/users/")
def get_all_users(database: dict = Depends(get_database)):
    return list(database.values())


@app.get("/users/{user_id}")
def get_user(user_id: int, database: dict = Depends(get_database)):
    if user_id in database:
        return database[user_id]
    return {"message": "пользователь не найден"}
