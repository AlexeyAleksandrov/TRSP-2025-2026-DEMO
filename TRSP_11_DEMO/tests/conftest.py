# файл с общими настройками и фикстурами для тестов
# фикстуры, определенные здесь, доступны во всех тестовых файлах

from fastapi.testclient import TestClient
from my_app.main import app
import pytest


# фикстура для создания тестового клиента FastAPI
# используется для отправки HTTP-запросов к приложению в тестах
@pytest.fixture
def client():
    return TestClient(app)


# фикстура с тестовыми данными пользователя
@pytest.fixture
def sample_user_data():
    return {
        "id": 1,
        "name": "Ivan Petrov",
        "email": "ivan.petrov@example.com"
    }


# фикстура с тестовыми данными о погоде
@pytest.fixture
def sample_weather_data():
    return {
        "city": "Moscow",
        "temperature": 15,
        "condition": "Cloudy",
        "humidity": 65
    }


# фикстура для очистки кеша перед каждым тестом
# autouse=True означает, что она выполняется автоматически
@pytest.fixture(autouse=True)
def clear_cache():
    from my_app.main import _cache
    _cache.clear()
    yield
    _cache.clear()
