from playwright.sync_api import Page, expect

from src.pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.items = page.locator('[data-test="inventory-item"]')
        self.item_names = page.locator('[data-test="inventory-item-name"]')
        self.checkout_button = page.get_by_role("button", name="Checkout")

    def expect_items(self, names: list[str]):
        expect(self.item_names).to_have_text(names)

    def checkout(self):
        self.checkout_button.click()
