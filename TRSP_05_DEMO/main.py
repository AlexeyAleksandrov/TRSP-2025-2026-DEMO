from fastapi import FastAPI, Query, Body, BackgroundTasks, Cookie, Response, Header
from uuid import UUID
from decimal import Decimal
from typing import Annotated
import asyncio

app = FastAPI()


@app.get("/items/{item_id}")
async def get_item(item_id: UUID):
    return {"item_id": item_id}


@app.get("/unique-items/")
async def get_unique_items(items: list[str] = Query(default=[])):
    unique_items = frozenset(items)
    return {"unique_items": list(unique_items)}


@app.get("/price/")
async def get_price(price: Decimal):
    return {"price": price}


@app.post("/upload/")
async def upload_file(file: bytes = Body()):
    return {"file_size": len(file)}


@app.get("/items/")
async def get_items(
    query: Annotated[str, Query(min_length=3, max_length=50)]
):
    return {"query": query}


@app.get("/async-task/")
async def my_task():
    start_time = asyncio.get_event_loop().time()
    await asyncio.sleep(1)
    end_time = asyncio.get_event_loop().time()
    return {
        "message": "Task completed",
        "duration": f"{end_time - start_time:.2f} seconds"
    }


@app.get("/async-root/")
async def read_root():
    await asyncio.sleep(1)
    return {"message": "Hello, World!"}


def write_notification(email: str, message=""):
    with open("log.txt", mode="w") as email_file:
        content = f"notification for {email}: {message}"
        email_file.write(content)


@app.post("/send-notification/{email}")
async def send_notification(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(write_notification, email, message="some notification")
    return {"message": "Notification sent in the background"}


@app.get("/read-cookie/")
async def read_items(ads_id: str | None = Cookie(default=None)):
    return {"ads_id": ads_id}


@app.get("/last-visit/")
def root(last_visit: str | None = Cookie(default=None)):
    return {"last_visit": last_visit}


@app.get("/set-cookie/")
def set_cookie(response: Response):
    response.set_cookie(key="user_id", value="12345", max_age=3600, httponly=True)
    return {"message": "Cookie has been set!"}


@app.get("/check-user-cookie/")
def check_user_cookie(user_id: str | None = Cookie(default=None)):
    return {"user_id": user_id}


@app.get("/set-secure-cookie/")
def set_secure_cookie(response: Response):
    response.set_cookie(
        key="session_token",
        value="abc123xyz",
        max_age=7200,
        httponly=True,
        secure=True,
        samesite="lax"
    )
    return {"message": "Secure cookie has been set!"}


@app.post("/logout/", status_code=204)
async def logout_user(response: Response):
    response.delete_cookie("example_access_token")
    return {"message": "Logged out successfully"}


@app.get("/read-headers/")
async def read_items(user_agent: Annotated[str | None, Header()] = None):
    return {"User-Agent": user_agent}


@app.get("/headers-conversion/")
async def read_items_conversion(user_agent: str | None = Header(None)):
    return {"User-Agent": user_agent}


@app.get("/headers-no-conversion/")
async def read_items_no_conversion(user_agent: str | None = Header(None, convert_underscores=False)):
    return {"user_agent": user_agent}


@app.get("/duplicate-headers/")
async def read_duplicate_headers(x_token: Annotated[list[str] | None, Header()] = None):
    return {"X-Token values": x_token}


@app.get("/get-user-agent/")
def root(user_agent: str = Header()):
    return {"User-Agent": user_agent}


@app.get("/set-response-header/")
def set_response_header():
    data = "Hello from here"
    return Response(content=data, media_type="text/plain", headers={"Secret-Code": "123459"})


@app.get("/set-header-attribute/")
def set_header_attribute(response: Response):
    response.headers["Secret-Code"] = "123459"
    return {"message": "Hello from my api"}
