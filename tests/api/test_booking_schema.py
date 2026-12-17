"""Контракт ответов: типы и набор полей."""
import allure
import pytest
from pydantic import ValidationError

from src.models import AuthResponse, Booking, BookingListItem, CreateBookingResponse

pytestmark = pytest.mark.regression


@allure.feature("Contract")
def test_auth_response_matches_schema(anonymous_client):
    response = anonymous_client.authenticate("admin", "password123")

    assert response.status_code == 200
    AuthResponse.model_validate(response.json())


@allure.feature("Contract")
def test_create_response_matches_schema(client, booking_payload):
    response = client.create_booking(booking_payload)
    try:
        CreateBookingResponse.model_validate(response.json())
    finally:
        client.delete_booking(response.json()["bookingid"])


@allure.feature("Contract")
def test_get_response_matches_schema(client, created_booking):
    response = client.get_booking(created_booking["id"])

    Booking.model_validate(response.json())


@allure.feature("Contract")
def test_list_items_match_schema(client, created_booking):
    items = client.list_bookings().json()

    assert items, "список бронирований пуст"
    for item in items[:50]:
        BookingListItem.model_validate(item)


@allure.feature("Contract")
@pytest.mark.parametrize(
    "broken",
    [
        {"firstname": "A", "lastname": "B", "totalprice": "100", "depositpaid": True,
         "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-02"}},
        {"firstname": "A", "lastname": "B", "totalprice": 100,
         "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-02"}},
        {"firstname": "A", "lastname": "B", "totalprice": 100, "depositpaid": True,
         "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-02"}, "extra": 1},
    ],
    ids=["price-is-string", "missing-depositpaid", "unexpected-field"],
)
def test_schema_itself_rejects_broken_booking(broken):
    """Страховка: сама схема должна ловить нарушения, иначе проверки выше бесполезны."""
    with pytest.raises(ValidationError):
        Booking.model_validate(broken)
