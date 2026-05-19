from fastapi import FastAPI
from electronics import electronicsroute
from gadgets import gadgetsroute

app = FastAPI()

# оба роутера имеют /info, но живут под разными префиксами
app.include_router(electronicsroute, prefix="/electronics")
app.include_router(gadgetsroute, prefix="/gadgets")


@app.get("/")
def index():
    return "добро пожаловать в магазин электроники"
