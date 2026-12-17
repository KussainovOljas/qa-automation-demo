"""CRUD бронирований через BookingClient (restful-booker)."""
import allure
import pytest

from conftest import make_booking_payload


@allure.feature("Booking")
@allure.story("Создание")
@pytest.mark.smoke
def test_create_booking_returns_id_and_echoes_payload(client, booking_payload):
    response = client.create_booking(booking_payload)
    try:
        assert response.status_code == 200
        body = response.json()
        assert isinstance(body["bookingid"], int)
        assert body["booking"] == booking_payload
    finally:
        client.delete_booking(response.json()["bookingid"])


@allure.feature("Booking")
@allure.story("Чтение")
@pytest.mark.smoke
def test_get_booking_returns_created_data(client, created_booking):
    response = client.get_booking(created_booking["id"])

    assert response.status_code == 200
    assert response.json() == created_booking["payload"]


@allure.feature("Booking")
@allure.story("Обновление")
def test_put_replaces_booking(client, created_booking):
    new_payload = make_booking_payload(firstname="Changed", totalprice=999)

    response = client.update_booking(created_booking["id"], new_payload)

    assert response.status_code == 200
    assert response.json() == new_payload
    assert client.get_booking(created_booking["id"]).json() == new_payload


@allure.feature("Booking")
@allure.story("Обновление")
def test_patch_changes_only_given_fields(client, created_booking):
    response = client.partial_update_booking(created_booking["id"], {"firstname": "Patched"})

    assert response.status_code == 200
    body = response.json()
    assert body["firstname"] == "Patched"
    assert body["lastname"] == created_booking["payload"]["lastname"]
    assert body["totalprice"] == created_booking["payload"]["totalprice"]


@allure.feature("Booking")
@allure.story("Удаление")
def test_deleted_booking_is_not_found(client, booking_payload):
    booking_id = client.create_booking(booking_payload).json()["bookingid"]

    delete_response = client.delete_booking(booking_id)
    get_response = client.get_booking(booking_id)

    assert delete_response.status_code == 201  # так отвечает restful-booker
    assert get_response.status_code == 404


@allure.feature("Booking")
@allure.story("Список")
def test_created_booking_appears_in_list(client, created_booking):
    response = client.list_bookings(firstname=created_booking["payload"]["firstname"])

    assert response.status_code == 200
    ids = [item["bookingid"] for item in response.json()]
    assert created_booking["id"] in ids
