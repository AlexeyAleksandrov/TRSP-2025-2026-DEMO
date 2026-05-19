from fastapi import APIRouter

electronicsroute = APIRouter()


@electronicsroute.get("/info")
def electronics():
    return {
        "detail": "роутер electronics",
        "name": "Electronics XYZ",
        "brand": "ABC Electronics",
    }
