import allure

from tests.urls import LOGIN_USER as LOGIN_USER_URL
from tests.urls import ORDERS as ORDERS_URL
from tests.urls import REGISTER_USER as REGISTER_USER_URL
from tests.urls import USER as USER_URL


@allure.step("Зарегистрировать тестового пользователя")
def register_user(api, api_url, credentials):
    return api.post(f"{api_url}{REGISTER_USER_URL}", json=credentials)


@allure.step("Войти под тестовым пользователем для очистки")
def login_user(api, api_url, credentials):
    return api.post(f"{api_url}{LOGIN_USER_URL}", json=credentials)


@allure.step("Удалить тестового пользователя")
def delete_user(api, api_url, access_token):
    return api.delete(
        f"{api_url}{USER_URL}",
        headers={"Authorization": access_token},
    )


@allure.step("Отправить запрос на изменение данных пользователя")
def update_user(api, api_url, payload, token=None):
    headers = {"Authorization": token} if token else {}
    return api.patch(
        f"{api_url}{USER_URL}",
        headers=headers,
        json=payload,
    )


@allure.step("Отправить запрос на создание заказа")
def create_order(api, api_url, ingredients, token=None):
    headers = {"Authorization": token} if token else {}
    return api.post(
        f"{api_url}{ORDERS_URL}",
        headers=headers,
        json={"ingredients": ingredients},
    )


@allure.step("Получить список заказов пользователя")
def get_user_orders(api, api_url, token=None):
    headers = {"Authorization": token} if token else {}
    return api.get(f"{api_url}{ORDERS_URL}", headers=headers)