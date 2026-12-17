"""База для Page Object: общий доступ к page и ожидание URL."""
import re

from playwright.sync_api import Page, expect


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(self.path)
        return self

    def expect_url(self, pattern: str):
        expect(self.page).to_have_url(re.compile(pattern))
