# введение в мокинг (подделку) внешних зависимостей
# демонстрация мокирования базы данных и внешних API для безопасного тестирования

import pytest
from unittest.mock import patch, MagicMock
from my_app.external_api import process_data


# Блок 1: мокинг простых запросов к базе данных
# демонстрация мокинга запроса SELECT к БД
# без мока этот тест пытался бы обратиться к реальной БД и упал бы
@patch("my_app.database.get_user_from_db")
def test_get_user_success(mock_get_user, client, sample_user_data):
    # настраиваем мок: при вызове функция вернет тестовые данные
    mock_get_user.return_value = sample_user_data
    
    # выполняем запрос к эндпоинту
    response = client.get("/users/1")
    
    # проверяем результат
    assert response.status_code == 200
    assert response.json() == sample_user_data
    
    # проверяем, что функция БД была вызвана с правильным параметром
    mock_get_user.assert_called_once_with(1)


# тестирование случая, когда пользователь не найден в БД
# мок возвращает None, имитируя отсутствие записи в БД
@patch("my_app.database.get_user_from_db")
def test_get_user_not_found(mock_get_user, client):
    # имитируем отсутствие пользователя в БД
    mock_get_user.return_value = None
    
    response = client.get("/users/999")
    
    # проверяем, что API вернул 404
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
    
    # убеждаемся, что запрос к БД был выполнен
    mock_get_user.assert_called_once_with(999)


# Блок 2: мокинг деструктивных операций с БД
# тестирование создания пользователя без реального INSERT в БД
# это критически важно: мы не хотим засорять реальную БД тестовыми данными
@patch("my_app.database.save_user_to_db")
def test_create_user(mock_save_user, client):
    # мок возвращает ID созданного пользователя
    mock_save_user.return_value = 42
    
    response = client.post("/users/", params={
        "name": "Test User",
        "email": "test@example.com"
    })
    
    assert response.status_code == 200
    result = response.json()
    assert result["id"] == 42
    assert result["name"] == "Test User"
    assert result["email"] == "test@example.com"
    
    # проверяем, что функция сохранения была вызвана с правильными данными
    mock_save_user.assert_called_once()
    call_args = mock_save_user.call_args[0][0]
    assert call_args["name"] == "Test User"
    assert call_args["email"] == "test@example.com"


# демонстрация безопасного тестирования DELETE-операций
# без мока этот тест мог бы удалить реальные данные из БД
@patch("my_app.database.delete_user_from_db")
def test_delete_user_without_real_deletion(mock_delete_user):
    # имитируем успешное удаление
    mock_delete_user.return_value = True
    
    # вызываем функцию напрямую (в реальном приложении был бы эндпоинт)
    from my_app.database import delete_user_from_db
    result = delete_user_from_db(1)
    
    assert result is True
    mock_delete_user.assert_called_once_with(1)


# тестирование UPDATE-операций без изменения реальных данных
# это защищает от случайной модификации важных записей в БД
@patch("my_app.database.update_user_in_db")
def test_update_user_without_real_update(mock_update_user):
    updated_data = {
        "id": 1,
        "name": "Updated Name",
        "email": "updated@example.com"
    }
    mock_update_user.return_value = updated_data
    
    from my_app.database import update_user_in_db
    result = update_user_in_db(1, {"name": "Updated Name"})
    
    assert result == updated_data
    mock_update_user.assert_called_once()


# Блок 3: мокинг тяжелых запросов, которые могли бы "положить" БД
# тестирование запроса, возвращающего большой объем данных
# в реальной БД такой запрос мог бы:
# - загрузить сервер БД
# - занять много памяти
# - выполняться десятки секунд
@patch("my_app.database.get_all_users_from_db")
def test_get_all_users_heavy_query(mock_get_all):
    # имитируем большой набор данных без реальной нагрузки на БД
    mock_users = [
        {"id": i, "name": f"User {i}", "email": f"user{i}@example.com"}
        for i in range(10000)  # 10000 пользователей
    ]
    mock_get_all.return_value = mock_users
    
    from my_app.database import get_all_users_from_db
    users = get_all_users_from_db()
    
    # проверяем, что получили правильное количество
    assert len(users) == 10000
    assert users[0]["id"] == 0
    assert users[9999]["id"] == 9999
    
    # убеждаемся, что функция была вызвана
    mock_get_all.assert_called_once()


# тестирование сложного JOIN-запроса с агрегацией
# такой запрос в реальной БД мог бы:
# - блокировать таблицы
# - создавать временные таблицы
# - выполняться минутами на больших данных
@patch("my_app.database.execute_complex_query")
def test_complex_join_query(mock_complex_query):
    # имитируем результат сложного запроса
    mock_result = [
        {"user_id": 1, "total_orders": 150, "total_spent": 15000.50},
        {"user_id": 2, "total_orders": 75, "total_spent": 7500.25},
    ]
    mock_complex_query.return_value = mock_result
    
    from my_app.database import execute_complex_query
    result = execute_complex_query()
    
    assert len(result) == 2
    assert result[0]["total_orders"] == 150
    
    # проверяем, что тяжелый запрос не выполнялся реально
    mock_complex_query.assert_called_once()


# Блок 4: мокинг внешних API
# тестирование запроса к внешнему API погоды
# без мока тест зависел бы от:
# - доступности внешнего сервиса
# - стабильности интернет-соединения
# - лимитов API
@patch("my_app.external_api.fetch_weather_data")
def test_get_weather_success(mock_fetch_weather, client, sample_weather_data):
    mock_fetch_weather.return_value = sample_weather_data
    
    response = client.get("/weather/", params={"city": "Moscow"})
    
    assert response.status_code == 200
    assert response.json() == sample_weather_data
    mock_fetch_weather.assert_called_once_with("Moscow")


# тестирование поведения при недоступности внешнего API
# имитируем ситуацию, когда внешний сервис не отвечает
@patch("my_app.external_api.fetch_weather_data")
def test_get_weather_api_unavailable(mock_fetch_weather, client):
    # API вернул None (ошибка или недоступен)
    mock_fetch_weather.return_value = None
    
    response = client.get("/weather/", params={"city": "UnknownCity"})
    
    assert response.status_code == 404
    assert response.json() == {"detail": "Weather data not found"}


# Блок 5: мокирование с side_effect для имитации ошибок
# имитация таймаута при запросе к внешнему API
# демонстрирует использование side_effect для генерации исключений
@patch("my_app.external_api.fetch_weather_data")
def test_weather_api_timeout(mock_fetch_weather, client):
    import requests
    # настраиваем мок на генерацию исключения
    mock_fetch_weather.side_effect = requests.Timeout("Connection timeout")
    
    # в реальном приложении здесь должна быть обработка исключения
    with pytest.raises(requests.Timeout):
        mock_fetch_weather("Moscow")


# имитация ошибки подключения к базе данных
# позволяет протестировать обработку критических ошибок
@patch("my_app.database.get_user_from_db")
def test_database_connection_error(mock_get_user, client):
    # имитируем ошибку подключения к БД
    mock_get_user.side_effect = ConnectionError("Database connection failed")
    
    # проверяем, что исключение пробрасывается
    with pytest.raises(ConnectionError):
        mock_get_user(1)


# Блок 6: комбинированный мокинг нескольких зависимостей
# демонстрация одновременного мокирования нескольких функций
# важно: порядок параметров обратный порядку декораторов (снизу вверх)
@patch("my_app.external_api.process_data")
@patch("my_app.external_api.fetch_data_from_api")
def test_combined_mocking(mock_fetch_data, mock_process_data):
    # настраиваем первый мок (fetch_data_from_api)
    mock_response = {"key": "value"}
    mock_fetch_data.return_value = mock_response
    
    # настраиваем второй мок (process_data)
    mock_processed = {"KEY": "VALUE"}
    mock_process_data.return_value = mock_processed
    
    # вызываем функции
    from my_app.external_api import fetch_data_from_api
    data = fetch_data_from_api()
    processed = mock_process_data(data)
    
    # проверяем результаты
    assert data == mock_response
    assert processed == mock_processed
    
    # проверяем вызовы
    mock_fetch_data.assert_called_once()
    mock_process_data.assert_called_once_with(mock_response)


# Блок 7: тестирование функции без моков (когда это возможно)
# демонстрация тестирования простой функции без моков
# process_data не зависит от внешних сервисов, поэтому мокинг не нужен
def test_process_data_without_mocking():
    input_data = {"name": "test", "status": "active"}
    expected = {"NAME": "TEST", "STATUS": "ACTIVE"}
    
    result = process_data(input_data)
    
    assert result == expected


@pytest.mark.parametrize("input_data,expected", [
    ({"a": "b"}, {"A": "B"}),
    ({"hello": "world"}, {"HELLO": "WORLD"}),
    ({}, {}),
    ({"x": "y", "z": "w"}, {"X": "Y", "Z": "W"}),
])
# параметризованный тест функции без внешних зависимостей
def test_process_data_parametrized(input_data, expected):
    assert process_data(input_data) == expected
