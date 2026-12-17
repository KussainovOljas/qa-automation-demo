"""Негативные сценарии и граничные значения."""
import allure
import pytest

from conftest import make_booking_payload

pytestmark = pytest.mark.regression

KNOWN_500 = pytest.mark.xfail(
    reason="restful-booker отвечает 500 на невалидный ввод вместо 400; strict: тест упадёт, когда это починят",
    strict=True,
)


@allure.feature("Booking")
@allure.story("Несуществующий ресурс")
@pytest.mark.parametrize("booking_id", [0, 999999999, -1, "abc"], ids=["zero", "huge", "negative", "string"])
def test_get_unknown_booking_returns_404(client, booking_id):
    assert client.get_booking(booking_id).status_code == 404


@allure.feature("Booking")
@allure.story("Невалидный ввод")
@KNOWN_500
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {k: v for k, v in make_booking_payload().items() if k != "firstname"},
        make_booking_payload(totalprice="abc"),
        make_booking_payload(depositpaid="maybe"),
        make_booking_payload(bookingdates=None),
    ],
    ids=["empty-body", "no-firstname", "price-is-text", "deposit-not-bool", "dates-null"],
)
def test_invalid_payload_is_rejected_with_4xx(client, payload):
    response = client.create_booking(payload)

    assert 400 <= response.status_code < 500


@allure.feature("Booking")
@allure.story("Граничные значения")
@pytest.mark.parametrize(
    "overrides",
    [
        {"totalprice": 0},
        {"firstname": "Ж" * 100},
        {"firstname": "Олжас", "lastname": "Кусаинов"},
        {"additionalneeds": ""},
    ],
    ids=["zero-price", "long-name", "cyrillic", "empty-needs"],
)
def test_boundary_values_are_stored_as_sent(client, overrides):
    payload = make_booking_payload(**overrides)
    response = client.create_booking(payload)
    assert response.status_code == 200
    booking_id = response.json()["bookingid"]
    try:
        stored = client.get_booking(booking_id).json()
        for key, value in overrides.items():
            assert stored[key] == value
    finally:
        client.delete_booking(booking_id)


@allure.feature("Booking")
@allure.story("Фильтры")
def test_list_filter_with_no_match_returns_empty_list(client):
    response = client.list_bookings(firstname="zzzNoSuchName123")

    assert response.status_code == 200
    assert response.json() == []
