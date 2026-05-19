from abc import ABC, abstractmethod
from fastapi import FastAPI, Depends


# ---- интерфейс ----

class Logger(ABC):
    @abstractmethod
    def log(self, message: str) -> None:
        pass


# ---- реализации ----

class ConsoleLogger(Logger):
    def log(self, message: str) -> None:
        print(f"[console] {message}")


class FileLogger(Logger):
    def log(self, message: str) -> None:
        with open("orders.log", "a", encoding="utf-8") as f:
            f.write(message + "\n")


# ---- сервис, зависящий только от интерфейса ----

class OrderService:
    def __init__(self, logger: Logger):
        self.logger = logger

    def place_order(self, item: str) -> str:
        self.logger.log(f"новый заказ: {item}")
        return f"заказ на '{item}' принят"


# ---- демонстрация без фреймворка ----
# меняем реализацию снаружи — OrderService об этом ничего не знает

if __name__ == "__main__":
    service_console = OrderService(logger=ConsoleLogger())
    service_console.place_order("ноутбук")

    service_file = OrderService(logger=FileLogger())
    service_file.place_order("мышь")


# ---- тот же паттерн через FastAPI Depends ----

app = FastAPI()


def get_logger() -> Logger:
    # здесь можно поменять реализацию на FileLogger без изменения эндпоинта
    return ConsoleLogger()


@app.post("/order")
def create_order(item: str, logger: Logger = Depends(get_logger)):
    service = OrderService(logger=logger)
    result = service.place_order(item)
    return {"result": result}
