"""Фикстуры UI-тестов (saucedemo.com: учебный сайт, логины опубликованы на его странице входа)."""
import pytest

from src.pages.cart_page import CartPage
from src.pages.checkout_page import CheckoutPage
from src.pages.inventory_page import InventoryPage
from src.pages.login_page import LoginPage

UI_BASE_URL = "https://www.saucedemo.com"
STANDARD_USER = "standard_user"
LOCKED_USER = "locked_out_user"
DEMO_PASSWORD = "secret_sauce"  # публичный демо-пароль со страницы сайта


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "base_url": UI_BASE_URL}


@pytest.fixture
def login_page(page):
    return LoginPage(page).open()


@pytest.fixture
def inventory(page, login_page):
    login_page.login(STANDARD_USER, DEMO_PASSWORD)
    inv = InventoryPage(page)
    inv.expect_loaded()
    return inv


@pytest.fixture
def cart_page(page):
    return CartPage(page)


@pytest.fixture
def checkout_page(page):
    return CheckoutPage(page)
