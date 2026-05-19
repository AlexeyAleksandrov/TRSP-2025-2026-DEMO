# проверка вызовов функций в тестах
# наглядные примеры использования assert_called_once, assert_called_with и других методов

import pytest
from unittest.mock import patch, MagicMock, call


# Блок 1: assert_called_once - проверка единичного вызова
# демонстрация assert_called_once()
# проверяет, что функция была вызвана ровно один раз
# полезно для проверки, что дорогостоящие операции не дублируются
@patch("my_app.external_api.fetch_expensive_data")
def test_assert_called_once_example(mock_fetch, client):
    # настраиваем мок
    mock_fetch.return_value = "expensive_result"
    
    # первый запрос - данные загружаются
    response = client.get("/cached-data/test-key")
    assert response.status_code == 200
    assert response.json()["from_cache"] is False
    
    # проверяем, что функция была вызвана ровно один раз
    mock_fetch.assert_called_once()
    
    # второй запрос - данные берутся из кеша
    response = client.get("/cached-data/test-key")
    assert response.json()["from_cache"] is True
    
    # функция по-прежнему должна быть вызвана только один раз
    mock_fetch.assert_called_once()


# демонстрация ситуации, когда assert_called_once() упадет
# если функция вызвана больше одного раза, тест провалится
@patch("my_app.database.get_user_from_db")
def test_assert_called_once_failure_example(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # вызываем функцию один раз
    get_user_from_db(1)
    mock_get_user.assert_called_once()  # успешно
    
    # вызываем второй раз
    get_user_from_db(2)
    
    # теперь assert_called_once() упадет
    with pytest.raises(AssertionError):
        mock_get_user.assert_called_once()


# Блок 2: assert_called_with - проверка аргументов последнего вызова
# демонстрация assert_called_with(*args, **kwargs)
# проверяет, что последний вызов функции был с определенными аргументами
@patch("my_app.database.get_user_from_db")
def test_assert_called_with_basic(mock_get_user, client, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    # делаем запрос для пользователя с ID=5
    client.get("/users/5")
    
    # проверяем, что функция БД была вызвана с аргументом 5
    mock_get_user.assert_called_with(5)


# демонстрация проверки вызова со сложными аргументами (словарь)
# показывает, как проверить, что функция получила правильную структуру данных
@patch("my_app.database.save_user_to_db")
def test_assert_called_with_dict_argument(mock_save_user, client):
    mock_save_user.return_value = 100
    
    # создаем пользователя
    client.post("/users/", params={
        "name": "Alice Smith",
        "email": "alice@example.com"
    })
    
    # проверяем, что save_user_to_db была вызвана со словарем,
    # содержащим правильные данные
    mock_save_user.assert_called_with({
        "name": "Alice Smith",
        "email": "alice@example.com"
    })


# демонстрация поведения assert_called_with при множественных вызовах
# проверяется только последний вызов
@patch("my_app.database.get_user_from_db")
def test_assert_called_with_multiple_calls(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # вызываем функцию несколько раз с разными аргументами
    get_user_from_db(1)
    get_user_from_db(2)
    get_user_from_db(3)
    
    # assert_called_with проверяет только последний вызов
    mock_get_user.assert_called_with(3)
    
    # если проверить другой аргумент - тест упадет
    with pytest.raises(AssertionError):
        mock_get_user.assert_called_with(1)


# Блок 3: assert_called_once_with - комбинация проверок
# демонстрация assert_called_once_with(*args, **kwargs)
# проверяет, что функция была вызвана ровно один раз с конкретными аргументами
# это самая строгая проверка
@patch("my_app.database.save_user_to_db")
def test_assert_called_once_with_success(mock_save_user, client):
    mock_save_user.return_value = 42
    
    # создаем одного пользователя
    client.post("/users/", params={
        "name": "Bob Johnson",
        "email": "bob@example.com"
    })
    
    # проверяем: вызов был ровно один раз и с правильными данными
    mock_save_user.assert_called_once_with({
        "name": "Bob Johnson",
        "email": "bob@example.com"
    })


# демонстрация провала assert_called_once_with
# если функция вызвана больше раза, тест упадет, даже если аргументы верны
@patch("my_app.database.save_user_to_db")
def test_assert_called_once_with_failure(mock_save_user, client):
    mock_save_user.return_value = 42
    
    # создаем двух пользователей
    client.post("/users/", params={"name": "User1", "email": "user1@example.com"})
    client.post("/users/", params={"name": "User2", "email": "user2@example.com"})
    
    # тест упадет, так как функция вызвана дважды
    with pytest.raises(AssertionError):
        mock_save_user.assert_called_once_with({
            "name": "User2",
            "email": "user2@example.com"
        })


# Блок 4: assert_not_called - проверка отсутствия вызовов
# демонстрация assert_not_called()
# проверяет, что функция не была вызвана вообще
# полезно для проверки работы кеширования
@patch("my_app.external_api.fetch_expensive_data")
def test_assert_not_called_with_cache(mock_fetch, client):
    # предварительно заполняем кеш напрямую
    from my_app.main import _cache
    _cache["cached-key"] = "cached_value"
    
    # делаем запрос к закешированным данным
    response = client.get("/cached-data/cached-key")
    assert response.json()["from_cache"] is True
    
    # функция fetch_expensive_data не должна была вызываться
    mock_fetch.assert_not_called()


# проверка, что деструктивная операция не вызывается при чтении
# гарантирует, что операция чтения не имеет побочных эффектов
@patch("my_app.database.delete_user_from_db")
def test_assert_not_called_on_read_operation(mock_delete):
    import my_app.database
    
    # пытаемся получить пользователя (операция чтения)
    # delete_user_from_db не должна вызываться
    with patch("my_app.database.get_user_from_db") as mock_get:
        mock_get.return_value = {"id": 1, "name": "Test"}
        my_app.database.get_user_from_db(1)
    
    # убеждаемся, что удаление не произошло
    mock_delete.assert_not_called()


# Блок 5: assert_called - проверка, что функция вызывалась хотя бы раз
# демонстрация assert_called()
# проверяет, что функция была вызвана хотя бы один раз
# не важно сколько раз и с какими аргументами
@patch("my_app.database.get_user_from_db")
def test_assert_called_at_least_once(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # вызываем функцию несколько раз
    get_user_from_db(1)
    get_user_from_db(2)
    get_user_from_db(3)
    
    # проверяем, что функция вызывалась
    mock_get_user.assert_called()


# демонстрация различия между assert_called() и assert_called_once()
@patch("my_app.external_api.fetch_weather_data")
def test_assert_called_difference_from_assert_called_once(mock_fetch):
    mock_fetch.return_value = {"temp": 20}
    
    from my_app.external_api import fetch_weather_data
    
    # вызываем три раза
    fetch_weather_data("Moscow")
    fetch_weather_data("London")
    fetch_weather_data("Paris")
    
    # assert_called() пройдет - функция вызывалась
    mock_fetch.assert_called()
    
    # assert_called_once() упадет - функция вызвана больше одного раза
    with pytest.raises(AssertionError):
        mock_fetch.assert_called_once()


# Блок 6: call_count - подсчет количества вызовов
# демонстрация использования call_count
# позволяет точно проверить количество вызовов функции
@patch("my_app.database.get_user_from_db")
def test_call_count_basic(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # изначально функция не вызывалась
    assert mock_get_user.call_count == 0
    
    # вызываем первый раз
    get_user_from_db(1)
    assert mock_get_user.call_count == 1
    
    # вызываем второй раз
    get_user_from_db(2)
    assert mock_get_user.call_count == 2
    
    # вызываем третий раз
    get_user_from_db(3)
    assert mock_get_user.call_count == 3


# демонстрация использования call_count для проверки логики повторных попыток
# в этом примере мы проверяем, что при разных ключах функция вызывается нужное количество раз
@patch("my_app.external_api.fetch_expensive_data")
def test_call_count_with_retry_logic(mock_fetch, client):
    mock_fetch.return_value = "result"
    
    # делаем три запроса с разными ключами
    client.get("/cached-data/key1")
    client.get("/cached-data/key2")
    client.get("/cached-data/key3")
    
    # функция должна быть вызвана три раза (по одному на каждый уникальный ключ)
    assert mock_fetch.call_count == 3


# проверка, что функция не вызывалась ни разу
# альтернатива assert_not_called() через проверку счетчика
@patch("my_app.external_api.fetch_weather_data")
def test_call_count_zero(mock_fetch, client):
    # не делаем никаких запросов
    assert mock_fetch.call_count == 0
    
    # это эквивалентно assert_not_called()
    mock_fetch.assert_not_called()


# Блок 7: assert_has_calls - проверка последовательности вызовов
# демонстрация assert_has_calls для проверки последовательности вызовов
# проверяет, что функция вызывалась с определенными аргументами в определенном порядке
@patch("my_app.database.get_user_from_db")
def test_assert_has_calls_ordered(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # вызываем функцию в определенном порядке
    get_user_from_db(1)
    get_user_from_db(2)
    get_user_from_db(3)
    
    # проверяем, что вызовы были в правильном порядке
    expected_calls = [call(1), call(2), call(3)]
    mock_get_user.assert_has_calls(expected_calls)


# демонстрация assert_has_calls с параметром any_order=True
# проверяет наличие вызовов независимо от порядка
@patch("my_app.database.get_user_from_db")
def test_assert_has_calls_unordered(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # вызываем в одном порядке
    get_user_from_db(3)
    get_user_from_db(1)
    get_user_from_db(2)
    
    # проверяем наличие вызовов в другом порядке
    expected_calls = [call(1), call(2), call(3)]
    mock_get_user.assert_has_calls(expected_calls, any_order=True)


# демонстрация assert_has_calls со сложными аргументами
# проверка последовательности вызовов с передачей словарей
@patch("my_app.database.save_user_to_db")
def test_assert_has_calls_complex_arguments(mock_save_user):
    mock_save_user.return_value = 1
    
    from my_app.database import save_user_to_db
    
    # создаем трех пользователей
    save_user_to_db({"name": "User1", "email": "user1@example.com"})
    save_user_to_db({"name": "User2", "email": "user2@example.com"})
    save_user_to_db({"name": "User3", "email": "user3@example.com"})
    
    # проверяем все вызовы
    expected_calls = [
        call({"name": "User1", "email": "user1@example.com"}),
        call({"name": "User2", "email": "user2@example.com"}),
        call({"name": "User3", "email": "user3@example.com"}),
    ]
    mock_save_user.assert_has_calls(expected_calls)


# Блок 8: комплексный пример с несколькими проверками
# комплексный пример, демонстрирующий использование разных видов проверок
# в одном тесте проверяется работа кеширования со всех сторон
@patch("my_app.external_api.fetch_expensive_data")
def test_comprehensive_assertions_example(mock_fetch, client):
    mock_fetch.return_value = "expensive_result"
    
    # изначально функция не вызывалась
    assert mock_fetch.call_count == 0
    mock_fetch.assert_not_called()
    
    # первый запрос - данные загружаются
    response1 = client.get("/cached-data/test-key")
    assert response1.json()["from_cache"] is False
    
    # функция вызвана один раз с правильным аргументом
    assert mock_fetch.call_count == 1
    mock_fetch.assert_called_once()
    mock_fetch.assert_called_with("test-key")
    mock_fetch.assert_called_once_with("test-key")
    
    # второй запрос - данные из кеша
    response2 = client.get("/cached-data/test-key")
    assert response2.json()["from_cache"] is True
    
    # счетчик не изменился - функция не вызывалась повторно
    assert mock_fetch.call_count == 1
    
    # запрос с другим ключом - новый вызов функции
    response3 = client.get("/cached-data/another-key")
    assert response3.json()["from_cache"] is False
    
    # теперь функция вызвана дважды
    assert mock_fetch.call_count == 2
    mock_fetch.assert_called_with("another-key")  # проверяем последний вызов
    
    # проверяем все вызовы
    expected_calls = [call("test-key"), call("another-key")]
    mock_fetch.assert_has_calls(expected_calls)


# Блок 9: практические советы
# резюме лучших практик использования проверок вызовов:
# 1. assert_called_once() - когда нужно убедиться, что операция выполнена ровно один раз
# 2. assert_called_with() - когда важны аргументы последнего вызова
# 3. assert_called_once_with() - самая строгая проверка (один раз + конкретные аргументы)
# 4. assert_not_called() - для проверки, что операция не выполнялась
# 5. assert_called() - минимальная проверка (хотя бы один вызов)
# 6. call_count - для точного подсчета количества вызовов
# 7. assert_has_calls() - для проверки последовательности вызовов
@patch("my_app.database.get_user_from_db")
def test_best_practices_summary(mock_get_user, sample_user_data):
    mock_get_user.return_value = sample_user_data
    
    from my_app.database import get_user_from_db
    
    # пример: проверяем, что операция выполнена правильное количество раз
    get_user_from_db(1)
    get_user_from_db(2)
    
    # используем call_count для явной проверки
    assert mock_get_user.call_count == 2
    
    # проверяем последний вызов
    mock_get_user.assert_called_with(2)
    
    # проверяем все вызовы
    mock_get_user.assert_has_calls([call(1), call(2)])
