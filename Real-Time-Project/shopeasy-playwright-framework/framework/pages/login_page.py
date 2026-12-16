import allure

from framework.pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def __init__(self, page):
        super().__init__(page)
        self.email = page.get_by_label("Email")
        self.password = page.get_by_label("Password")
        self.submit = page.get_by_role("button", name="Log in")
        self.error = page.get_by_test_id("login-error")

    def login(self, email: str, password: str):
        with allure.step(f"Log in as {email}"):
            self.email.fill(email)
            self.password.fill(password)
            self.submit.click()
        from framework.pages.products_page import ProductsPage
        return ProductsPage(self.page)                 # call .wait_for_results() before using the list
