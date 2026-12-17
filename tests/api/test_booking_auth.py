"""Авторизация: кто может менять и удалять бронирования."""
import allure
import pytest

from conftest import make_booking_payload
from src.api_client import BookingClient

pytestmark = pytest.mark.regression


@pytest.fixture
def forged_client():
    c = BookingClient()
    c.token = "forged-token-123"
    yield c
    c.close()


@allure.feature("Auth")
@allure.story("Вход")
@pytest.mark.parametrize(
    "username, password",
    [("admin", "wrong"), ("wrong", "password123"), ("", ""), ("admin", "")],
    ids=["bad-password", "bad-username", "both-empty", "empty-password"],
)
def test_bad_credentials_give_no_token(anonymous_client, username, password):
    response = anonymous_client.authenticate(username, password)

    # restful-booker отвечает 200 и причиной вместо 401: проверяем фактическое поведение
    body = response.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


@allure.feature("Auth")
@allure.story("Доступ без токена")
@pytest.mark.parametrize("operation", ["put", "patch", "delete"])
def test_write_operations_without_token_are_forbidden(anonymous_client, created_booking, operation):
    booking_id = created_booking["id"]
    calls = {
        "put": lambda: anonymous_client.update_booking(booking_id, make_booking_payload()),
        "patch": lambda: anonymous_client.partial_update_booking(booking_id, {"firstname": "X"}),
        "delete": lambda: anonymous_client.delete_booking(booking_id),
    }

    response = calls[operation]()

    assert response.status_code == 403


@allure.feature("Auth")
@allure.story("Поддельный токен")
@pytest.mark.parametrize("operation", ["put", "patch", "delete"])
def test_write_operations_with_forged_token_are_forbidden(forged_client, created_booking, operation):
    booking_id = created_booking["id"]
    calls = {
        "put": lambda: forged_client.update_booking(booking_id, make_booking_payload()),
        "patch": lambda: forged_client.partial_update_booking(booking_id, {"firstname": "X"}),
        "delete": lambda: forged_client.delete_booking(booking_id),
    }

    response = calls[operation]()

    assert response.status_code == 403


@allure.feature("Auth")
@allure.story("Данные не меняются после отказа")
def test_forbidden_update_does_not_change_booking(anonymous_client, client, created_booking):
    anonymous_client.partial_update_booking(created_booking["id"], {"firstname": "Hacked"})

    assert client.get_booking(created_booking["id"]).json()["firstname"] == created_booking["payload"]["firstname"]


@allure.feature("Auth")
@allure.story("Чтение открыто")
def test_read_is_allowed_without_token(anonymous_client, created_booking):
    assert anonymous_client.get_booking(created_booking["id"]).status_code == 200
