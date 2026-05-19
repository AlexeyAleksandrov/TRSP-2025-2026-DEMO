from fastapi import FastAPI
from app.config import load_config
from app.logger import logger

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


@app.get("/error")
def trigger_error():
    logger.error("This is a test error!")
    return {"error": "This is a test error endpoint"}
