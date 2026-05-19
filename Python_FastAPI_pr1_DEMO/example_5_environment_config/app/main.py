from fastapi import FastAPI
from app.config import load_config

app = FastAPI()

config = load_config()


@app.get("/")
def read_root():
    return {"message": "Hello, MIREA!"}


@app.get("/config")
def get_config_info():
    return {
        "debug": config.debug,
        "secret_key": config.secret_key[:5] + "...",
        "database_url": config.db.database_url
    }
