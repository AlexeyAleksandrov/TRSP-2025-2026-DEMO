from fastapi import FastAPI

from app.config import load_config
from app.logger import logger
from app.models import User


app = FastAPI()
config = load_config()


@app.get("/")
def read_root():
    logger.info("Handling request to root endpoint")

    return {"message": "Hello, MIREA!"}


@app.get("/db")
def get_db_info():
    logger.info(f"Connecting to database: {config.db.database_url}")
    return {"database_url": config.db.database_url}


@app.post("/user")
async def create_user(user: User):
    logger.info(f"Creating user: {user.username}")
    print(f"Мы получили от юзера {user.username} такое сообщение: {user.message}")
    return user
