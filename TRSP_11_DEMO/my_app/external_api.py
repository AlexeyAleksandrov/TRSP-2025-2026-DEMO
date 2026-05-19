# модуль для работы с внешними API
# демонстрирует необходимость мокинга внешних зависимостей

import requests
from typing import Dict, Optional


# получает данные о погоде из внешнего API
# в реальном приложении выполнялся бы HTTP-запрос
def fetch_weather_data(city: str) -> Optional[Dict]:
    # в реальном приложении:
    # response = requests.get(f"https://api.weather.com/v1/weather?city={city}")
    # return response.json() if response.status_code == 200 else None
    raise NotImplementedError("This function should be mocked in tests")


# получает данные, запрос которых требует много времени
# используется для демонстрации кеширования
def fetch_expensive_data(key: str) -> str:
    # в реальном приложении это мог быть долгий запрос к API
    raise NotImplementedError("This function should be mocked in tests")


# выполняет запрос к внешнему API
# пример из методических указаний
def fetch_data_from_api() -> Optional[Dict]:
    response = requests.get("https://api.example.com/data")
    if response.status_code == 200:
        return response.json()
    return None


# обрабатывает данные, полученные из API
# простая функция, которую можно тестировать без моков
def process_data(data: Dict) -> Dict:
    return {key.upper(): value.upper() for key, value in data.items()}
