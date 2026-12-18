import allure
import pytest

from tests.api import login_user, register_user, update_user
from tests.helpers import (
    authorized_password_update_matches,
    authorized_profile_update_matches,
    login_matches_user,
    make_incomplete_user_payload,
    make_invalid_credentials,
    make_updated_value,
    registration_matches_user,
    response_matches_status_and_success,
    unauthorized_password_update_is_rejected,
    unauthorized_profile_update_preserves_user,
)


@allure.suite("Пользователь")
@allure.sub_suite("Регистрация")
@allure.feature("Регистрация")
class TestUserRegistration:
    @pytest.mark.parametrize(
        ("missing_field", "field_label"),
        [
            ("email", "почты"),
            ("password", "пароля"),
            ("name", "имени"),
        ],
        ids=["почта", "пароль", "имя"],
    )
    @allure.title("Ошибка регистрации без обязательного поля: {field_label}")
    def test_registration_rejects_missing_required_field(
        self, api, api_url, missing_field, field_label
    ):
        payload = make_incomplete_user_payload(missing_field)
        response = register_user(api, api_url, payload)

        assert response_matches_status_and_success(response, 403, False)

    @allure.title("Успешная регистрация нового пользователя")
    def test_registration_creates_unique_user(self, user):
        assert registration_matches_user(
            user["registration_response"],
            user["email"],
            user["name"],
        )

    @allure.title("Ошибка регистрации уже существующего пользователя")
    def test_registration_rejects_existing_user(self, api, api_url, user):
        response = register_user(
            api,
            api_url,
            {
                "email": user["email"],
                "password": user["password"],
                "name": user["name"],
            },
        )

        assert response_matches_status_and_success(response, 403, False)


@allure.suite("Пользователь")
@allure.sub_suite("Авторизация")
@allure.feature("Авторизация")
class TestUserLogin:
    @allure.title("Успешный вход зарегистрированного пользователя")
    def test_login_succeeds_for_registered_user(self, api, api_url, user):
        response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": user["password"]},
        )

        assert login_matches_user(response, user["email"])

    @pytest.mark.parametrize(
        ("invalid_field", "field_label"),
        [
            ("email", "почтой"),
            ("password", "паролем"),
        ],
        ids=["неверная почта", "неверный пароль"],
    )
    @allure.title("Ошибка входа с неверными данными: {field_label}")
    def test_login_rejects_incorrect_credentials(
        self, api, api_url, user, invalid_field, field_label
    ):
        credentials = make_invalid_credentials(user, invalid_field)
        response = login_user(api, api_url, credentials)

        assert response_matches_status_and_success(response, 401, False)


@allure.suite("Пользователь")
@allure.sub_suite("Изменение данных")
@allure.feature("Изменение данных пользователя")
class TestUserUpdate:
    @allure.title("Авторизованный пользователь может изменить email")
    def test_authorized_user_can_update_email(self, api, api_url, user):
        updated_email = make_updated_value("updated-{token}@example.com")
        update_response = update_user(
            api,
            api_url,
            {"email": updated_email},
            user["accessToken"],
        )
        login_response = login_user(
            api,
            api_url,
            {"email": updated_email, "password": user["password"]},
        )

        assert authorized_profile_update_matches(
            update_response,
            login_response,
            "email",
            updated_email,
        )

    @allure.title("Авторизованный пользователь может изменить имя")
    def test_authorized_user_can_update_name(self, api, api_url, user):
        updated_name = make_updated_value("Updated {token}")
        update_response = update_user(
            api,
            api_url,
            {"name": updated_name},
            user["accessToken"],
        )
        login_response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": user["password"]},
        )

        assert authorized_profile_update_matches(
            update_response,
            login_response,
            "name",
            updated_name,
        )

    @allure.title("Авторизованный пользователь может изменить пароль")
    def test_authorized_user_can_update_password(self, api, api_url, user):
        updated_password = make_updated_value("Updated-{token}-password")
        update_response = update_user(
            api,
            api_url,
            {"password": updated_password},
            user["accessToken"],
        )
        login_response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": updated_password},
        )

        assert authorized_password_update_matches(update_response, login_response)

    @pytest.mark.parametrize(
        ("field", "new_value", "field_label"),
        [
            ("email", "updated-{token}@example.com", "почты"),
            ("name", "Updated {token}", "имени"),
        ],
        ids=["почта", "имя"],
    )
    @allure.title("Изменение поля без авторизации отклонено: {field_label}")
    def test_unauthorized_user_cannot_update_profile_fields(
        self, api, api_url, user, field, new_value, field_label
    ):
        updated_value = make_updated_value(new_value)
        update_response = update_user(api, api_url, {field: updated_value})
        login_response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": user["password"]},
        )
        assert unauthorized_profile_update_preserves_user(
            update_response,
            login_response,
            user,
            field,
        )

    @allure.title("Изменение пароля без авторизации отклонено")
    def test_unauthorized_user_cannot_update_password(self, api, api_url, user):
        updated_password = make_updated_value("Updated-{token}-password")
        update_response = update_user(
            api,
            api_url,
            {"password": updated_password},
        )
        original_login_response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": user["password"]},
        )
        changed_password_response = login_user(
            api,
            api_url,
            {"email": user["email"], "password": updated_password},
        )

        assert unauthorized_password_update_is_rejected(
            update_response,
            original_login_response,
            changed_password_response,
        )
