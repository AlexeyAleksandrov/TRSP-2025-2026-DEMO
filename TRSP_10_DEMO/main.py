import logging
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from models import (
    ItemsResponse,
    CustomExceptionModel,
    Item,
    ManualItem,
    ValidatorItem,
    ItemWithSize
)

# uvicorn main:app --reload

# настройка базового логгера
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="TRSP Error Handling Demo", version="1.0")


# --- БЛОК 1: Кастомные исключения ---

class CustomException(HTTPException):
    def __init__(self, detail: str, status_code: int = 400, message: str = None):
        super().__init__(status_code=status_code, detail=detail)
        self.message = message or detail


@app.exception_handler(CustomException)
async def custom_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


@app.get("/items/{item_id}/", tags=["Custom Exceptions"])
async def read_item(item_id: int):
    if item_id == 42:
        raise CustomException(detail="Item not found", status_code=404)
    return {"item_id": item_id}


# --- БЛОК 2: Логирование ---

@app.get("/logging/debug", tags=["Logging"])
async def log_debug_example():
    logger.debug("это сообщение уровня DEBUG для детальной диагностики")
    return {"message": "Debug log created", "level": "DEBUG"}


@app.get("/logging/info", tags=["Logging"])
async def log_info_example():
    logger.info("это информационное сообщение о нормальной работе приложения")
    return {"message": "Info log created", "level": "INFO"}


@app.get("/logging/warning", tags=["Logging"])
async def log_warning_example():
    logger.warning("это предупреждение о потенциальной проблеме")
    return {"message": "Warning log created", "level": "WARNING"}


@app.get("/logging/error", tags=["Logging"])
async def log_error_example():
    logger.error("это сообщение об ошибке, которая была обработана")
    return {"message": "Error log created", "level": "ERROR"}


@app.get("/logging/critical", tags=["Logging"])
async def log_critical_example():
    logger.critical("это критическая ошибка, требующая немедленного внимания")
    return {"message": "Critical log created", "level": "CRITICAL"}


# --- БЛОК 3: Глобальные обработчики исключений ---

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"необработанное исключение: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"error": "Global: Internal server error"}
    )


@app.get("/global/error", tags=["Global Handlers"])
async def trigger_global_error():
    # симулируем непредусмотренное исключение
    result = 1 / 0
    return {"result": result}


# --- БЛОК 4: Модели валидации ошибок ---

class EnhancedCustomException(HTTPException):
    def __init__(self, detail: str, status_code: int, message: str):
        super().__init__(status_code=status_code, detail=detail)
        self.message = message


@app.exception_handler(EnhancedCustomException)
async def enhanced_exception_handler(request: Request, exc: EnhancedCustomException) -> JSONResponse:
    error = jsonable_encoder(
        CustomExceptionModel(
            status_code=exc.status_code,
            er_message=exc.message,
            er_details=exc.detail
        )
    )
    return JSONResponse(status_code=exc.status_code, content=error)


@app.get(
    "/error-models/{item_id}/",
    response_model=ItemsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Items by ID",
    description="возвращает item_id по ID. если item_id равен 42, возвращается исключение со статусом 404",
    responses={
        status.HTTP_200_OK: {'model': ItemsResponse},
        status.HTTP_404_NOT_FOUND: {'model': CustomExceptionModel},
    },
    tags=["Error Models"]
)
async def read_item_with_model(item_id: int):
    if item_id == 42:
        raise EnhancedCustomException(
            detail="Item not found",
            status_code=404,
            message="вы пытаетесь получить элемент, которого не существует. попробуйте ввести другой item_id"
        )
    return ItemsResponse(item_id=item_id)


# --- БЛОК 5: Валидация данных ---

# 5.1 введение в ошибки валидации
@app.post("/validation/basic", tags=["Validation"])
async def create_basic_item(item: Item):
    return {"message": "Item created", "item": item}


# 5.2 обработка ошибок кастомной валидации - вариант 1 (ручная проверка)
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    logger.warning(f"ошибка ручной валидации: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={
            "error": "Manual validation failed",
            "message": str(exc)
        }
    )


@app.post("/validation/manual", tags=["Validation"])
async def create_manual_item(item: ManualItem):
    # ручная проверка данных
    if item.price < 0:
        raise ValueError("Price must be non-negative")
    
    return {"message": "Item created", "item": item}


# 5.3 обработка ошибок валидации - универсальный обработчик
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"ошибка валидации: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation error",
            "details": [
                {
                    "field": err["loc"][-1],
                    "message": err["msg"]
                } 
                for err in exc.errors()
            ],
            "body": exc.body
        }
    )


@app.post("/validation/validator", tags=["Validation"])
async def create_validator_item(item: ValidatorItem):
    return {"message": "Item created", "item": item}


@app.post("/validation/with-body", tags=["Validation"])
async def create_item_with_body(item: ItemWithSize):
    return item
