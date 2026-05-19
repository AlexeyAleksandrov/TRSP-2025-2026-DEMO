# демонстрация написания первого модульного теста для FastAPI
# основы тестирования эндпоинтов с различными входными данными

import pytest


# Блок 1: базовые тесты эндпоинтов
# проверка корневого эндпоинта
def test_read_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to FastAPI Testing Demo"}


# тест сложения положительных чисел
def test_calculate_sum_positive_numbers(client):
    response = client.get("/sum/", params={"a": 5, "b": 10})
    assert response.status_code == 200
    assert response.json() == {"result": 15}


# тест сложения отрицательных чисел
def test_calculate_sum_negative_numbers(client):
    response = client.get("/sum/", params={"a": -8, "b": -3})
    assert response.status_code == 200
    assert response.json() == {"result": -11}


# тест сложения с нулем
def test_calculate_sum_with_zero(client):
    response = client.get("/sum/", params={"a": 0, "b": 7})
    assert response.status_code == 200
    assert response.json() == {"result": 7}


# Блок 2: тесты на ошибки валидации
# тест на отсутствие обязательного параметра
def test_calculate_sum_missing_parameter(client):
    response = client.get("/sum/", params={"a": 3})
    # FastAPI возвращает 422 при ошибке валидации
    assert response.status_code == 422
    # проверяем структуру ответа с ошибкой
    error_detail = response.json()["detail"]
    assert len(error_detail) > 0
    assert error_detail[0]["loc"] == ["query", "b"]
    assert error_detail[0]["type"] == "missing"


# тест на передачу неверного типа данных
def test_calculate_sum_invalid_type(client):
    response = client.get("/sum/", params={"a": "invalid", "b": 10})
    assert response.status_code == 422


# тест на передачу двух неверных параметров
def test_calculate_sum_both_parameters_invalid(client):
    response = client.get("/sum/", params={"a": "abc", "b": "def"})
    assert response.status_code == 422
    error_detail = response.json()["detail"]
    # должно быть две ошибки валидации
    assert len(error_detail) == 2


# Блок 3: параметризованные тесты
@pytest.mark.parametrize(
    "a, b, expected_status, expected_result",
    [
        (5, 10, 200, 15),           # обычное сложение
        (-8, -3, 200, -11),         # отрицательные числа
        (0, 7, 200, 7),             # ноль и положительное
        (100, -50, 200, 50),        # положительное и отрицательное
        (999999, 1, 200, 1000000),  # большие числа
    ]
)
# параметризованный тест для проверки различных комбинаций входных данных
def test_calculate_sum_parametrized(a, b, expected_status, expected_result, client):
    response = client.get("/sum/", params={"a": a, "b": b})
    assert response.status_code == expected_status
    if expected_status == 200:
        assert response.json() == {"result": expected_result}


@pytest.mark.parametrize(
    "a, b",
    [
        ("invalid", 10),    # строка вместо первого числа
        (10, "invalid"),    # строка вместо второго числа
        ("abc", "def"),     # обе строки
        (None, 5),          # None вместо числа
    ]
)
# параметризованный тест для проверки различных некорректных входных данных
def test_calculate_sum_invalid_inputs(a, b, client):
    params = {}
    if a is not None:
        params["a"] = a
    if b is not None:
        params["b"] = b
    
    response = client.get("/sum/", params=params)
    assert response.status_code == 422


# Блок 4: тесты с использованием фикстур
# демонстрация использования пользовательской фикстуры
# в этом примере используем id из фикстуры для вычислений
def test_sum_with_fixture_data(client, sample_user_data):
    user_id = sample_user_data["id"]
    response = client.get("/sum/", params={"a": user_id, "b": 10})
    assert response.status_code == 200
    assert response.json() == {"result": 11}


# Блок 5: тесты с логированием ошибок
# демонстрация обработки ошибок в тестах
# полезно для отладки упавших тестов
def test_calculate_sum_with_error_handling(client):
    try:
        response = client.get("/sum/", params={"a": 5, "b": 10})
        assert response.status_code == 200
        result = response.json()
        assert "result" in result, "Ключ 'result' отсутствует в ответе"
        assert result["result"] == 15, f"Ожидалось 15, получено {result['result']}"
    except AssertionError as e:
        pytest.fail(f"Тест не прошел: {e}")
    except Exception as e:
        pytest.fail(f"Неожиданная ошибка: {e}")
