from fastapi import FastAPI

api_v1_app = FastAPI()


@api_v1_app.get("/sub/")
def read_sub():
    return {"message": "ответ из суб-приложения v1"}
