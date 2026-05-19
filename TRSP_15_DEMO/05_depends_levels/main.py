from fastapi import FastAPI, APIRouter, Depends


def get_current_user():
    return {"username": "johndoe"}


def check_version():
    # пример глобальной зависимости — валидация версии клиента
    # значение не передаётся в обработчики, срабатывает на каждый запрос
    print("глобальная зависимость: проверка версии клиента")


# глобальная зависимость применяется ко всем маршрутам приложения
app = FastAPI(dependencies=[Depends(check_version)])


# зависимость на уровне роутера — срабатывает для всех маршрутов этого роутера
# значение тоже не передаётся внутрь обработчиков
router = APIRouter(
    prefix="/items",
    dependencies=[Depends(get_current_user)],
)


@router.get("/")
def read_items():
    return [{"item_id": "Foo"}, {"item_id": "Bar"}]


@router.get("/{item_id}")
def read_item(item_id: str):
    return {"item_id": item_id}


app.include_router(router)


# зависимость на уровне конкретного эндпоинта — значение передаётся в функцию
@app.get("/profile")
def get_profile(user: dict = Depends(get_current_user)):
    return {"profile": user}
