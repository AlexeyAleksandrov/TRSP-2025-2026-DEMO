# модуль для работы с базой данных
# в реальном приложении здесь были бы запросы к БД через SQLAlchemy или другую ORM
# для демонстрации используются заглушки

from typing import Dict, Optional, List


# получает данные пользователя из базы данных по ID
# в реальном приложении выполнялся бы SQL-запрос
def get_user_from_db(user_id: int) -> Optional[Dict]:
    # в реальном приложении здесь был бы запрос к БД
    # например: session.query(User).filter(User.id == user_id).first()
    raise NotImplementedError("This function should be mocked in tests")


# сохраняет нового пользователя в базу данных
# возвращает ID созданного пользователя
def save_user_to_db(user_data: Dict) -> int:
    # в реальном приложении здесь был бы INSERT-запрос
    # например: session.add(user); session.commit(); return user.id
    raise NotImplementedError("This function should be mocked in tests")


# получает список всех пользователей из базы данных
# потенциально тяжелая операция для БД
def get_all_users_from_db() -> List[Dict]:
    # в реальном приложении: session.query(User).all()
    raise NotImplementedError("This function should be mocked in tests")


# удаляет пользователя из базы данных
# деструктивная операция, которую опасно выполнять в тестах
def delete_user_from_db(user_id: int) -> bool:
    # в реальном приложении: session.query(User).filter(User.id == user_id).delete()
    raise NotImplementedError("This function should be mocked in tests")


# обновляет данные пользователя в базе данных
# возвращает обновленные данные или None, если пользователь не найден
def update_user_in_db(user_id: int, user_data: Dict) -> Optional[Dict]:
    # в реальном приложении: UPDATE-запрос
    raise NotImplementedError("This function should be mocked in tests")


# выполняет сложный JOIN-запрос к нескольким таблицам
# такой запрос может серьезно нагрузить реальную БД
def execute_complex_query() -> List[Dict]:
    # в реальном приложении: сложный JOIN с агрегацией
    raise NotImplementedError("This function should be mocked in tests")
