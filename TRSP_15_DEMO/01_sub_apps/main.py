from fastapi import FastAPI
from api_v1 import api_v1_app

app = FastAPI()

# суб-приложение монтируется под префикс /v1
# у него будет своя документация: /v1/docs
app.mount("/v1", api_v1_app)


@app.get("/")
def root():
    return {"message": "главное приложение"}
