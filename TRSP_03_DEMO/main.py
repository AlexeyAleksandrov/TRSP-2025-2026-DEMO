# main.py
from datetime import datetime

from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel
from typing import Annotated, Optional  # про это будет чуть позднее в курсе
from fastapi import FastAPI, File, UploadFile, Query
from typing import List
app = FastAPI()

@app.get("/users")
def get_users():
    return {"message": "Список пользователей"}

@app.post("/users")
def create_user():
    return {"message": "Создан новый пользователь"}

@app.put("/users/{user_id}")
def update_user(user_id: int):
    return {"message": f"Пользователь {user_id} обновлён"}

@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    return {"message": f"Пользователь {user_id} удалён"}

# дополним main.py
@app.options("/")
def options_example():
    return {"message": "Этот запрос проверяет, какие методы доступны"}

@app.head("/")
def head_example():
    return {"message": "Ответ без тела (только заголовки)"}

@app.patch("/users/{user_id}")
def patch_user(user_id: int):
    return {"message": f"Пользователь {user_id} частично обновлён"}

@app.trace("/")
def trace_example():
    return {"message": "TRACE-запрос вернёт сам себя"}




@app.post("/submit/")
async def submit_form(username: str = Form(...), password: str = Form(...)
):
    return {"username": username, "password_length": len(password) }







# дополним main.py
@app.post("/register/")
async def register_user(
    username: str = Form(...),
    email: str = Form(...),
    age: int = Form(...),
    password: str = Form(...)
):
    return {
        "username": username,
        "email": email,
        "age": age,
        "password_length": len(password)
    }


class User(BaseModel):
    name: str
    age: int

# @app.post("/users/")
# async def create_user(user: User):
#     return {"message": f"Пользователь {user.name} создан!", "user": user}


class UserResponse(BaseModel):
    message: str
    user: User
    year: int

@app.post("/users/", response_model=UserResponse)
async def create_user(user: User):
    return {
        "message": f"Пользователь {user.name} создан!",
        "user": user,
        "year": 2026-user.age
    }

class Event(BaseModel):
    name: str
    timestamp: datetime

@app.post("/events/")
async def create_event(event: Event):
    return { "time": event.timestamp.year }


@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    return {"file_size": len(file)}

@app.post("/uploadfile/")
async def create_upload_file(file: UploadFile):
    return {"filename": file.filename}

@app.post("/multiple-files/")
async def upload_multiple_files(files: List[UploadFile]):
    return {"filenames": [file.filename for file in files]}

# новый роут в main.py
@app.post("/upload-image/")
async def upload_image(file: UploadFile):
    if file.content_type not in ["image/jpeg", "image/png"]:
        return {"error": "Только JPG и PNG разрешены"}
    return {"filename": file.filename, "content_type": file.content_type}


fake_items_db = [
    {"item_name": "Foo"},
    {"item_name": "Bar"},
    {"item_name": "Baz"}
]

@app.get("/items/")
async def read_item(
    skip: int = Query(1, alias="start", ge=0),
    limit: int = Query(2, le=100)
):
    return fake_items_db[skip: skip + limit]


class UserCRUD(BaseModel):
    username: str
    email: str
    age: int
    active: bool = True

class UserCreate(BaseModel):
    username: str
    email: str
    age: int
    active: bool = True

users_db = {}
user_id_counter = 1

@app.post("/api/users/")
async def create_user_crud(user: UserCreate):
    global user_id_counter
    user_id = user_id_counter
    users_db[user_id] = user.dict()
    user_id_counter += 1
    return {"id": user_id, "user": users_db[user_id]}

@app.get("/api/users/")
async def get_users_crud(
    skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
    limit: int = Query(10, le=100, description="Максимальное количество записей"),
    active: Optional[bool] = Query(None, description="Фильтр по статусу активности")
):
    users_list = []
    for user_id, user_data in users_db.items():
        if active is not None and user_data.get("active") != active:
            continue
        users_list.append({"id": user_id, **user_data})
    
    return {
        "total": len(users_list),
        "skip": skip,
        "limit": limit,
        "users": users_list[skip:skip + limit]
    }

@app.get("/api/users/{user_id}")
async def get_user_by_id(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return {"id": user_id, "user": users_db[user_id]}

@app.put("/api/users/{user_id}")
async def update_user_crud(user_id: int, user: UserCreate):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    users_db[user_id] = user.dict()
    return {"id": user_id, "user": users_db[user_id], "message": "Пользователь полностью обновлён"}

@app.delete("/api/users/{user_id}")
async def delete_user_crud(
    user_id: int,
    permanent: bool = Query(False, description="Окончательное удаление или только деактивация")
):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    if permanent:
        deleted_user = users_db.pop(user_id)
        return {"message": "Пользователь удалён навсегда", "user": deleted_user}
    else:
        users_db[user_id]["active"] = False
        return {"message": "Пользователь деактивирован", "user": users_db[user_id]}
