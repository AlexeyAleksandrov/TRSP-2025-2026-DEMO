from fastapi import APIRouter

gadgetsroute = APIRouter()


@gadgetsroute.get("/info")
def gadgets():
    return {
        "detail": "роутер gadgets",
        "name": "Cool Gadget",
        "manufacturer": "Gadget Co.",
    }
