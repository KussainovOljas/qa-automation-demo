"""UI-сценарии интернет-магазина saucedemo.com через Page Object."""
import allure
import pytest
from playwright.sync_api import expect

from tests.ui.conftest import DEMO_PASSWORD, LOCKED_USER, STANDARD_USER

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@allure.feature("UI")
@allure.story("Вход")
@pytest.mark.smoke
def test_standard_user_can_log_in(login_page, page):
    login_page.login(STANDARD_USER, DEMO_PASSWORD)

    login_page.expect_url(r"/inventory\.html")
    expect(page.locator('[data-test="title"]')).to_have_text("Products")


@allure.feature("UI")
@allure.story("Вход")
@pytest.mark.parametrize(
    "username, password, message",
    [
        (LOCKED_USER, DEMO_PASSWORD, "Sorry, this user has been locked out"),
        (STANDARD_USER, "wrong", "Username and password do not match"),
        ("", DEMO_PASSWORD, "Username is required"),
        (STANDARD_USER, "", "Password is required"),
    ],
    ids=["locked-user", "wrong-password", "no-username", "no-password"],
)
def test_login_errors(login_page, username, password, message):
    login_page.login(username, password)

    login_page.expect_error(message)
    login_page.expect_url(r"saucedemo\.com/$")


@allure.feature("UI")
@allure.story("Доступ без входа")
def test_inventory_requires_login(page):
    page.goto("/inventory.html")

    expect(page.locator('[data-test="error"]')).to_contain_text("only access '/inventory.html' when you are logged in")


@allure.feature("UI")
@allure.story("Корзина")
@pytest.mark.smoke
def test_add_items_updates_cart_badge_and_cart(inventory, cart_page):
    inventory.add_to_cart(BACKPACK)
    inventory.add_to_cart(BIKE_LIGHT)
    expect(inventory.cart_badge).to_have_text("2")

    inventory.open_cart()

    cart_page.expect_items([BACKPACK, BIKE_LIGHT])


@allure.feature("UI")
@allure.story("Корзина")
def test_remove_item_updates_badge(inventory):
    inventory.add_to_cart(BACKPACK)
    inventory.add_to_cart(BIKE_LIGHT)

    inventory.remove_from_cart(BACKPACK)

    expect(inventory.cart_badge).to_have_text("1")


@allure.feature("UI")
@allure.story("Оформление заказа")
@pytest.mark.smoke
def test_checkout_happy_path(inventory, cart_page, checkout_page):
    inventory.add_to_cart(BACKPACK)
    inventory.open_cart()
    cart_page.checkout()

    checkout_page.fill_info("Test", "User", "050000")
    checkout_page.finish()

    checkout_page.expect_order_complete()


@allure.feature("UI")
@allure.story("Оформление заказа")
@pytest.mark.parametrize(
    "first, last, postal, message",
    [
        ("", "User", "050000", "First Name is required"),
        ("Test", "", "050000", "Last Name is required"),
        ("Test", "User", "", "Postal Code is required"),
    ],
    ids=["no-first-name", "no-last-name", "no-postal-code"],
)
def test_checkout_form_validation(inventory, cart_page, checkout_page, first, last, postal, message):
    inventory.add_to_cart(BACKPACK)
    inventory.open_cart()
    cart_page.checkout()

    checkout_page.fill_info(first, last, postal)

    checkout_page.expect_error(message)


@allure.feature("UI")
@allure.story("Выход")
def test_logout_returns_to_login(inventory, login_page):
    inventory.logout()

    expect(login_page.login_button).to_be_visible()
