"""Тонкий клиент для restful-booker (https://restful-booker.herokuapp.com).

Тесты работают через методы клиента, а не через прямые вызовы httpx:
адреса, заголовки, таймауты и логирование живут в одном месте.
"""
import logging

import allure
import httpx

log = logging.getLogger(__name__)

BASE_URL = "https://restful-booker.herokuapp.com"


class BookingClient:
    def __init__(self, base_url: str = BASE_URL, timeout: float = 15.0):
        self._http = httpx.Client(
            base_url=base_url,
            timeout=timeout,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        self.token: str | None = None

    # --- служебное ---------------------------------------------------------
    def _request(self, method: str, path: str, *, auth: bool = False, **kwargs) -> httpx.Response:
        headers = dict(kwargs.pop("headers", {}))
        if auth and self.token:
            headers["Cookie"] = f"token={self.token}"
        with allure.step(f"{method} {path}"):
            response = self._http.request(method, path, headers=headers, **kwargs)
            log.info("%s %s -> %s", method, path, response.status_code)
        return response

    def close(self) -> None:
        self._http.close()

    # --- авторизация -------------------------------------------------------
    def authenticate(self, username: str, password: str) -> httpx.Response:
        response = self._request("POST", "/auth", json={"username": username, "password": password})
        if response.status_code == 200:
            self.token = response.json().get("token")
        return response

    # --- бронирования ------------------------------------------------------
    def create_booking(self, payload: dict) -> httpx.Response:
        return self._request("POST", "/booking", json=payload)

    def get_booking(self, booking_id: int) -> httpx.Response:
        return self._request("GET", f"/booking/{booking_id}")

    def list_bookings(self, **filters) -> httpx.Response:
        return self._request("GET", "/booking", params=filters)

    def update_booking(self, booking_id: int, payload: dict) -> httpx.Response:
        return self._request("PUT", f"/booking/{booking_id}", auth=True, json=payload)

    def partial_update_booking(self, booking_id: int, payload: dict) -> httpx.Response:
        return self._request("PATCH", f"/booking/{booking_id}", auth=True, json=payload)

    def delete_booking(self, booking_id: int) -> httpx.Response:
        return self._request("DELETE", f"/booking/{booking_id}", auth=True)
