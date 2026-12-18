import allure
import pytest

from tests.api import create_order, get_user_orders
from tests.data import INGREDIENTS
from tests.helpers import (
    invalid_ingredient_hash_is_rejected,
    order_creation_matches,
    personal_orders_contain_created_order,
    response_matches_status_and_success,
)


@allure.suite("Заказы")
@allure.sub_suite("Создание заказа")
@allure.feature("Создание заказа")
class TestCreateOrder:
    @pytest.mark.parametrize(
        ("ingredients", "expected_status", "ingredient_case"),
        [
            (INGREDIENTS, 200, "с ингредиентами"),
            ([], 400, "без ингредиентов"),
        ],
        ids=["с ингредиентами", "без ингредиентов"],
    )
    @allure.title("Создание заказа авторизованным пользователем {ingredient_case}")
    def test_authorized_user_can_create_order_with_or_without_ingredients(
        self, api, api_url, user, ingredients, expected_status, ingredient_case
    ):
        response = create_order(
            api,
            api_url,
            ingredients,
            user["accessToken"],
        )

        assert order_creation_matches(
            response,
            expected_status,
            has_ingredients=bool(ingredients),
        )

    @pytest.mark.parametrize(
        ("ingredients", "expected_status", "ingredient_case"),
        [
            (INGREDIENTS, 200, "с ингредиентами"),
            ([], 400, "без ингредиентов"),
        ],
        ids=["с ингредиентами", "без ингредиентов"],
    )
    @allure.title("Создание заказа без авторизации {ingredient_case}")
    def test_guest_can_create_order_with_or_without_ingredients(
        self, api, api_url, ingredients, expected_status, ingredient_case
    ):
        response = create_order(api, api_url, ingredients)

        assert order_creation_matches(
            response,
            expected_status,
            has_ingredients=bool(ingredients),
        )

    @allure.title("Заказ с неверным хешем ингредиента отклонён")
    def test_create_order_rejects_invalid_ingredient_hash(
        self, api, api_url, user
    ):
        response = create_order(
            api,
            api_url,
            ["invalid-ingredient-hash"],
            user["accessToken"],
        )

        assert invalid_ingredient_hash_is_rejected(response)


@allure.suite("Заказы")
@allure.sub_suite("Получение заказов пользователя")
@allure.feature("Заказы пользователя")
class TestUserOrders:
    @allure.title("Авторизованный пользователь получает свои заказы")
    def test_authorized_user_can_get_personal_orders(self, api, api_url, user):
        create_response = create_order(
            api,
            api_url,
            INGREDIENTS,
            user["accessToken"],
        )
        orders_response = get_user_orders(
            api,
            api_url,
            user["accessToken"],
        )

        assert personal_orders_contain_created_order(
            create_response,
            orders_response,
        )

    @allure.title("Неавторизованный пользователь не получает заказы")
    def test_guest_cannot_get_personal_orders(self, api, api_url):
        response = get_user_orders(api, api_url)

        assert response_matches_status_and_success(response, 401, False)
