"""Общие фикстуры API-тестов."""
import pytest

from src.api_client import BookingClient


def make_booking_payload(**overrides) -> dict:
    payload = {
        "firstname": "Test",
        "lastname": "User",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-03-01", "checkout": "2026-03-05"},
        "additionalneeds": "Breakfast",
    }
    payload.update(overrides)
    return payload


@pytest.fixture(scope="session")
def anonymous_client():
    """Клиент без токена: для проверки отказов в доступе."""
    c = BookingClient()
    yield c
    c.close()


@pytest.fixture(scope="session")
def client():
    """Клиент с токеном, один на весь прогон."""
    c = BookingClient()
    response = c.authenticate("admin", "password123")
    assert response.status_code == 200 and c.token, "не удалось получить токен"
    yield c
    c.close()


@pytest.fixture
def booking_payload():
    return make_booking_payload()


@pytest.fixture
def created_booking(client, booking_payload):
    """Создаёт бронирование и удаляет его после теста, даже если тест упал."""
    response = client.create_booking(booking_payload)
    assert response.status_code == 200, response.text
    booking_id = response.json()["bookingid"]
    yield {"id": booking_id, "payload": booking_payload}
    client.delete_booking(booking_id)
