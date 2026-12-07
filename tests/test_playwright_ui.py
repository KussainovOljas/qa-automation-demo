"""UI-тесты на Playwright (pytest-playwright) против публичного сайта playwright.dev.

Что показывают тесты:
- локаторы по роли и тексту (get_by_role), а не хрупкие CSS-селекторы;
- автоожидания Playwright: явных sleep нет, expect() сам ждёт условия;
- изоляция: каждый тест получает свой browser context (фикстура `page`).
"""
import re

import allure
from playwright.sync_api import Page, expect

BASE_URL = "https://playwright.dev/"


@allure.feature("UI")
@allure.story("Главная страница")
def test_home_page_title_and_hero(page: Page):
    page.goto(BASE_URL)

    expect(page).to_have_title(re.compile("Playwright"))
    expect(page.get_by_role("link", name="Get started")).to_be_visible()


@allure.feature("UI")
@allure.story("Навигация")
def test_get_started_opens_installation_page(page: Page):
    page.goto(BASE_URL)

    with allure.step("Нажать «Get started»"):
        page.get_by_role("link", name="Get started").click()

    with allure.step("Проверить, что открылась страница Installation"):
        expect(page).to_have_url(re.compile(r"/docs/intro"))
        expect(page.get_by_role("heading", name="Installation", exact=True)).to_be_visible()
