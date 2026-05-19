from datetime import date
from pydantic import BaseModel


# Функция с аннотацией типа параметра, что позволяет получать поддержку проверки типов в IDE
def main(user_id: str):
    return user_id


# Еще один пример создания модели Pydantic
class User(BaseModel):
    id: int
    name: str
    joined: date


# Модель User может быть использована для создания объектов и распаковки JSON-запросов:
my_user: User = User(id=3, name="John Doe", joined="2018-07-19")

second_user_data = {
    "id": 4,
    "name": "Mary",
    "joined": "2018-11-30",
}

my_second_user: User = User(**second_user_data)

print("=== Пример 1: Создание пользователя напрямую ===")
print(f"User: {my_user}")
print(f"ID: {my_user.id}, Name: {my_user.name}, Joined: {my_user.joined}")

print("\n=== Пример 2: Создание пользователя из словаря ===")
print(f"User: {my_second_user}")
print(f"ID: {my_second_user.id}, Name: {my_second_user.name}, Joined: {my_second_user.joined}")

print("\n=== Демонстрация автоматического преобразования дат ===")
print(f"Строка '2018-07-19' автоматически преобразована в date: {my_user.joined} (type: {type(my_user.joined).__name__})")
