from fastapi import FastAPI, Response, Header, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import uuid
import re
from datetime import datetime

app = FastAPI()

# ============================================================================
# ЗАДАНИЕ 5.1 - Простая аутентификация через cookies с UUID
# ============================================================================

# хранилище пользователей (в памяти)
users_db = {
    "user123": "password123",
    "admin": "admin123"
}

# хранилище активных сессий: {token: {"username": "...", "password": "..."}}
sessions_51 = {}


class LoginData(BaseModel):
    username: str
    password: str


@app.post("/login")
def login_51(data: LoginData, response: Response):
    """
    эндпоинт для входа в систему
    проверяет логин и пароль, создает UUID токен и сохраняет данные в него
    """
    # проверяем, есть ли пользователь в базе
    if data.username not in users_db or users_db[data.username] != data.password:
        return {"message": "Invalid credentials"}
    
    # генерируем UUID токен
    session_token = str(uuid.uuid4())
    
    # сохраняем данные пользователя в сессии
    sessions_51[session_token] = {
        "username": data.username,
        "password": data.password
    }
    
    # устанавливаем cookie с токеном
    # !!! возвращаем браузеру заголовок set-cookie с токеном
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True
    )
    
    return {"message": "Login successful"}


@app.get("/user")
def get_user_51(session_token: Optional[str] = None):
    """
    защищенный эндпоинт, требующий валидный токен в cookies
    """
    # !!! при отправке запроса, браузер сам подставит куки из прошлого запроса
    # проверяем наличие токена
    if not session_token:
        return {"message": "Unauthorized"}, 401
    
    # проверяем, есть ли токен в активных сессиях
    if session_token not in sessions_51:
        return {"message": "Unauthorized"}, 401
    
    # извлекаем данные из сессии
    user_data = sessions_51[session_token]
    username = user_data["username"]
    password = user_data["password"]
    
    # проверяем, что данные из токена соответствуют базе
    if username not in users_db or users_db[username] != password:
        return {"message": "Unauthorized"}, 403
    
    # возвращаем информацию о пользователе
    return {
        "username": username,
        "profile": {
            "id": session_token,
            "status": "active"
        }
    }


# ============================================================================
# ЗАДАНИЕ 5.2 - Добавление подписи к токену через XOR
# ============================================================================

# секретный ключ для подписи
SECRET_KEY_52 = "for_alimov_albert_key"

# хранилище активных сессий для 5.2
sessions_52 = {}

# !!! сначала делаем вспомогательные функции для создания/проверки подписи на основе простого XOR, без RSA, но если хотите, можно в интернете поискать примеры RSA

def create_signature(user_id: str) -> str:
    """
    создает подпись для user_id используя XOR с секретным ключом
    """
    # преобразуем user_id и секретный ключ в байты
    user_id_bytes = user_id.encode()
    key_bytes = SECRET_KEY_52.encode()
    
    # выполняем XOR между байтами
    signature_bytes = bytearray()
    for i in range(len(user_id_bytes)):
        # используем ключ циклически
        key_byte = key_bytes[i % len(key_bytes)]
        signature_bytes.append(user_id_bytes[i] ^ key_byte)
    
    # преобразуем результат в hex строку
    return signature_bytes.hex()


def verify_signature(user_id: str, signature: str) -> bool:
    """
    проверяет подпись, выполняя обратное XOR
    """
    try:
        # преобразуем hex подпись обратно в байты
        signature_bytes = bytes.fromhex(signature)
        key_bytes = SECRET_KEY_52.encode()
        
        # выполняем обратное XOR
        original_bytes = bytearray()
        for i in range(len(signature_bytes)):
            key_byte = key_bytes[i % len(key_bytes)]
            original_bytes.append(signature_bytes[i] ^ key_byte)
        
        # проверяем, что получили исходный user_id
        return original_bytes.decode() == user_id
    except:
        return False


@app.post("/login52")
def login_52(data: LoginData, response: Response):
    """
    эндпоинт для входа с подписанным токеном
    """
    # проверяем учетные данные
    if data.username not in users_db or users_db[data.username] != data.password:
        return {"message": "Invalid credentials"}
    
    # генерируем UUID для пользователя
    user_id = str(uuid.uuid4())
    
    # создаем подпись
    signature = create_signature(user_id)
    
    # формируем токен в формате user_id.signature
    session_token = f"{user_id}.{signature}"
    
    # сохраняем данные в сессии
    sessions_52[user_id] = {
        "username": data.username,
        "password": data.password
    }
    
    # устанавливаем cookie
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=3600  # 1 час для примера
    )
    
    return {"message": "Login successful"}


@app.get("/profile")
def get_profile_52(session_token: Optional[str] = None, response: Response = None):
    """
    защищенный эндпоинт с проверкой подписи
    """
    # проверяем наличие токена
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    # разбиваем токен на части
    parts = session_token.split(".")
    if len(parts) != 2:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    user_id, signature = parts
    
    # проверяем подпись
    if not verify_signature(user_id, signature):
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    # проверяем, есть ли сессия
    if user_id not in sessions_52:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    # возвращаем профиль
    user_data = sessions_52[user_id]
    return {
        "username": user_data["username"],
        "user_id": user_id,
        "profile": "active"
    }


# ============================================================================
# ЗАДАНИЕ 5.3 - Добавление timestamp для управления сессиями
# ============================================================================

# хранилище сессий для 5.3
sessions_53 = {}


def create_token_with_timestamp(user_id: str) -> str:
    """
    создает токен с timestamp и подписью
    формат: user_id.timestamp.signature
    """
    # получаем текущее время в виде timestamp
    timestamp = int(datetime.now().timestamp())
    
    # создаем строку для подписи
    data_to_sign = f"{user_id}.{timestamp}"
    
    # создаем подпись
    signature = create_signature(data_to_sign)
    
    # формируем полный токен
    # !!! мы просто тупо вставляем время, в которое был создан токен в середину через timestamp, это всё отличие
    return f"{user_id}.{timestamp}.{signature}"


def verify_token_with_timestamp(token: str):
    """
    проверяет токен с timestamp
    возвращает (user_id, timestamp, is_valid)
    """
    # !!! тут не проверяется время, проверяется чисто подпись
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None, None, False
        
        user_id, timestamp_str, signature = parts
        timestamp = int(timestamp_str)
        
        # проверяем подпись
        data_to_sign = f"{user_id}.{timestamp}"
        if not verify_signature(data_to_sign, signature):
            return None, None, False
        
        return user_id, timestamp, True
    except:
        return None, None, False


@app.post("/login53")
def login_53(data: LoginData, response: Response):
    """
    эндпоинт для входа с управлением сессиями
    """
    # проверяем учетные данные
    if data.username not in users_db or users_db[data.username] != data.password:
        return {"message": "Invalid credentials"}
    
    # генерируем UUID для пользователя
    user_id = str(uuid.uuid4())
    
    # создаем токен с timestamp
    session_token = create_token_with_timestamp(user_id)
    
    # сохраняем данные в сессии
    sessions_53[user_id] = {
        "username": data.username,
        "password": data.password
    }
    
    # устанавливаем cookie с max_age = 300 секунд (5 минут)
    # !!! тут важно, что мы сократили время жизни куки до 5 минут, чтобы они сами удалялись браузером после 5 минут
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300
    )
    
    return {"message": "Login successful"}


@app.get("/profile53")
def get_profile_53(session_token: Optional[str] = None, response: Response = None):
    """
    защищенный эндпоинт с проверкой времени сессии и автопродлением
    """
    # проверяем наличие токена
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    # проверяем токен
    user_id, last_activity, is_valid = verify_token_with_timestamp(session_token)
    
    if not is_valid:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    # проверяем, есть ли сессия
    if user_id not in sessions_53:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    # получаем текущее время
    # !!! а вот тут как раз всплывает то время, которое мы засунули в токен, если время >3 и <5 минут, то выдаём новый токен, а если нет, то нет
    current_time = int(datetime.now().timestamp())
    time_passed = current_time - last_activity
    
    # если прошло более 5 минут (300 секунд), сессия истекла
    if time_passed > 300:
        response.status_code = 401
        return {"message": "Session expired"}
    
    # если прошло от 3 до 5 минут, продлеваем сессию
    if time_passed >= 180:  # 180 секунд = 3 минуты
        # создаем новый токен с текущим временем
        new_token = create_token_with_timestamp(user_id)
        
        # обновляем cookie
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            max_age=300
        )
    
    # возвращаем профиль
    user_data = sessions_53[user_id]
    return {
        "username": user_data["username"],
        "user_id": user_id,
        "session_status": "active",
        "last_activity": last_activity,
        "time_passed_seconds": time_passed
    }


# ============================================================================
# ЗАДАНИЕ 5.4 - Работа с заголовками HTTP
# ============================================================================

@app.get("/headers")
def get_headers(
    user_agent: Optional[str] = Header(None, alias="User-Agent"),
    accept_language: Optional[str] = Header(None, alias="Accept-Language")
):
    """
    эндпоинт для извлечения и проверки заголовков
    """
    # проверяем наличие обязательных заголовков
    if not user_agent or not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required headers: User-Agent and Accept-Language"
        )
    
    # простая валидация формата Accept-Language
    # формат: en-US,en;q=0.9,es;q=0.8 (язык-регион или язык с весом)
    pattern = r'^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=[0-9]\.[0-9])?)*$'
    
    if not re.match(pattern, accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language format"
        )
    
    # возвращаем заголовки
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }


# ============================================================================
# ЗАДАНИЕ 5.5 - Использование Pydantic модели для заголовков
# ============================================================================

class CommonHeaders(BaseModel):
    """
    модель для извлечения общих заголовков
    """
    user_agent: str = Field(alias="User-Agent")
    accept_language: str = Field(alias="Accept-Language")
    
    class Config:
        # позволяет использовать alias для полей
        populate_by_name = True


@app.get("/headers55")
def get_headers_55(
    user_agent: str = Header(alias="User-Agent"),
    accept_language: str = Header(alias="Accept-Language")
):
    """
    эндпоинт для извлечения заголовков с использованием модели
    """
    # создаем экземпляр модели
    headers = CommonHeaders(
        user_agent=user_agent,
        accept_language=accept_language
    )
    
    # опциональная валидация формата Accept-Language
    pattern = r'^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=[0-9]\.[0-9])?)*$'
    if not re.match(pattern, headers.accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language format"
        )
    
    # возвращаем заголовки
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }


@app.get("/info")
def get_info(
    user_agent: str = Header(alias="User-Agent"),
    accept_language: str = Header(alias="Accept-Language"),
    response: Response = None
):
    """
    расширенный эндпоинт с дополнительным полем и заголовком в ответе
    """
    # создаем экземпляр модели
    headers = CommonHeaders(
        user_agent=user_agent,
        accept_language=accept_language
    )
    
    # опциональная валидация формата Accept-Language
    pattern = r'^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=[0-9]\.[0-9])?)*$'
    if not re.match(pattern, headers.accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language format"
        )
    
    # получаем текущее серверное время
    server_time = datetime.now().isoformat()
    
    # добавляем заголовок X-Server-Time в ответ
    response.headers["X-Server-Time"] = server_time
    
    # возвращаем расширенный ответ
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }


# для запуска приложения:
# uvicorn main:app --reload
