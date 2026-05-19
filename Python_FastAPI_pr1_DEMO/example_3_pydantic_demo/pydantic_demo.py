from datetime import datetime
from pydantic import BaseModel


# Создаём модель данных, которая обычно располагается в файле models.py
class User(BaseModel):
    id: int
    name: str = "John Doe"
    signup_ts: datetime | None = None
    friends: list[int] = []


# Внешние данные, имитирующие входящий JSON
external_data = {
    "id": "123",
    "signup_ts": "2017-06-01 12:22",
    "friends": [1, "2", b"3"],
}

# Имитация распаковки входящих данных в коде приложения
user = User(**external_data)
print(user)
# > User id=123 name='John Doe' signup_ts=datetime.datetime(2017, 6, 1, 12, 22) friends=[1, 2, 3]
print(user.id)
# > 123

print("\n=== Демонстрация автоматического преобразования типов ===")
print(f"ID получен как строка '123', но преобразован в int: {user.id} (type: {type(user.id).__name__})")
print(f"Дата получена как строка, но преобразована в datetime: {user.signup_ts}")
print(f"Друзья содержали разные типы [1, '2', b'3'], все преобразованы в int: {user.friends}")
print(f"Имя не было передано, использовано значение по умолчанию: {user.name}")
