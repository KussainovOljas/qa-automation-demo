"""API-тесты на pytest + httpx против публичного сервиса jsonplaceholder.typicode.com.

Показывают: фикстуру с общим клиентом, parametrize, проверку кодов, схемы и
негативных сценариев, шаги и вложения Allure.
"""
import allure
import httpx
import pytest

BASE_URL = "https://jsonplaceholder.typicode.com"


@pytest.fixture(scope="session")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=10) as c:
        yield c


@allure.feature("API")
@allure.story("Получение ресурса")
def test_get_post_has_expected_fields(client):
    with allure.step("GET /posts/1"):
        r = client.get("/posts/1")

    assert r.status_code == 200
    body = r.json()
    assert set(body) >= {"userId", "id", "title", "body"}
    assert body["id"] == 1


@allure.feature("API")
@allure.story("Негативные сценарии")
@pytest.mark.parametrize(
    "post_id, expected_status",
    [(1, 200), (100, 200), (999999, 404)],
    ids=["first", "last", "not-found"],
)
def test_get_post_status_codes(client, post_id, expected_status):
    r = client.get(f"/posts/{post_id}")
    assert r.status_code == expected_status


@allure.feature("API")
@allure.story("Создание ресурса")
def test_create_post_returns_201_and_echoes_payload(client):
    payload = {"title": "qa-demo", "body": "автотест", "userId": 1}

    r = client.post("/posts", json=payload)

    assert r.status_code == 201
    created = r.json()
    assert created["title"] == payload["title"]
    assert "id" in created
