import uuid

import allure


@allure.step("Подготовить данные уникального пользователя")
def make_user_payload():
    return {
        "email": f"api-test-{uuid.uuid4().hex}@example.com",
        "password": f"Test-{uuid.uuid4().hex}",
        "name": f"API test {uuid.uuid4().hex[:8]}",
    }


@allure.step("Убрать обязательное поле из данных пользователя")
def make_incomplete_user_payload(missing_field):
    payload = make_user_payload()
    payload.pop(missing_field)
    return payload


@allure.step("Подготовить неверные данные для входа")
def make_invalid_credentials(user, invalid_field):
    credentials = {
        "email": user["email"],
        "password": user["password"],
    }
    credentials[invalid_field] = f"Wrong-{uuid.uuid4().hex}"
    return credentials


@allure.step("Подготовить новое значение поля профиля")
def make_updated_value(template):
    return template.format(token=uuid.uuid4().hex)


@allure.step("Проверить ответ с ошибкой")
def response_matches_status_and_success(response, status_code, success):
    return (
        response.status_code == status_code
        and response.json().get("success") is success
    )


@allure.step("Проверить успешную регистрацию пользователя")
def registration_matches_user(response, email, name):
    body = response.json()
    return (
        response.status_code == 200
        and body.get("success") is True
        and bool(body.get("accessToken"))
        and body.get("user", {}).get("email") == email
        and body.get("user", {}).get("name") == name
    )


@allure.step("Проверить успешный вход пользователя")
def login_matches_user(response, email):
    body = response.json()
    return (
        response.status_code == 200
        and body.get("success") is True
        and bool(body.get("accessToken"))
        and body.get("user", {}).get("email") == email
    )


@allure.step("Проверить авторизованное изменение email или имени")
def authorized_profile_update_matches(
    update_response, login_response, field, updated_value
):
    update_body = update_response.json()
    login_body = login_response.json()
    return (
        update_response.status_code == 200
        and update_body.get("success") is True
        and update_body.get("user", {}).get(field) == updated_value
        and login_response.status_code == 200
        and login_body.get("success") is True
        and login_body.get("user", {}).get(field) == updated_value
    )


@allure.step("Проверить авторизованное изменение пароля")
def authorized_password_update_matches(update_response, login_response):
    update_body = update_response.json()
    login_body = login_response.json()
    return (
        update_response.status_code == 200
        and update_body.get("success") is True
        and login_response.status_code == 200
        and login_body.get("success") is True
    )


@allure.step("Проверить отклонение изменения email или имени без авторизации")
def unauthorized_profile_update_preserves_user(
    update_response, login_response, user, field
):
    login_body = login_response.json()
    current_user = login_body.get("user", {})
    return (
        update_response.status_code == 401
        and update_response.json().get("success") is False
        and login_response.status_code == 200
        and login_body.get("success") is True
        and current_user.get(field) == user[field]
    )


@allure.step("Проверить отклонение изменения пароля без авторизации")
def unauthorized_password_update_is_rejected(
    update_response, original_login_response, changed_password_response
):
    return (
        update_response.status_code == 401
        and update_response.json().get("success") is False
        and original_login_response.status_code == 200
        and original_login_response.json().get("success") is True
        and changed_password_response.status_code == 401
        and changed_password_response.json().get("success") is False
    )


@allure.step("Проверить ответ на создание заказа")
def order_creation_matches(response, expected_status, has_ingredients):
    body = response.json()
    expected_success = has_ingredients
    has_order_number = bool(body.get("order", {}).get("number"))
    return (
        response.status_code == expected_status
        and body.get("success") is expected_success
        and has_order_number is expected_success
    )


@allure.step("Проверить отклонение заказа с неверным хешем ингредиента")
def invalid_ingredient_hash_is_rejected(response):
    return (
        response.status_code == 500
        and "Internal Server Error" in response.text
    )


@allure.step("Проверить наличие созданного заказа в ленте пользователя")
def personal_orders_contain_created_order(create_response, orders_response):
    create_body = (
        create_response.json()
        if create_response.status_code == 200
        else {}
    )
    created_order_number = create_body.get("order", {}).get("number")
    orders_body = orders_response.json()
    orders = orders_body.get("orders", [])
    return (
        create_response.status_code == 200
        and orders_response.status_code == 200
        and orders_body.get("success") is True
        and isinstance(orders, list)
        and any(
            order.get("number") == created_order_number
            for order in orders
            if isinstance(order, dict)
        )
    )