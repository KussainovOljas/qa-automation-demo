from playwright.sync_api import Page, expect

from src.pages.base_page import BasePage


class InventoryPage(BasePage):
    path = "/inventory.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.title = page.locator('[data-test="title"]')
        self.items = page.locator('[data-test="inventory-item"]')
        self.cart_badge = page.locator('[data-test="shopping-cart-badge"]')
        self.cart_link = page.locator('[data-test="shopping-cart-link"]')
        self.menu_button = page.get_by_role("button", name="Open Menu")
        self.logout_link = page.locator('[data-test="logout-sidebar-link"]')

    def expect_loaded(self):
        expect(self.title).to_have_text("Products")

    def item(self, name: str):
        return self.items.filter(has_text=name)

    def add_to_cart(self, name: str):
        self.item(name).get_by_role("button", name="Add to cart").click()

    def remove_from_cart(self, name: str):
        self.item(name).get_by_role("button", name="Remove").click()

    def open_cart(self):
        self.cart_link.click()

    def logout(self):
        self.menu_button.click()
        self.logout_link.click()
