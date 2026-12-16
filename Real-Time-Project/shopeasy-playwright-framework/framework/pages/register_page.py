from framework.pages.base_page import BasePage


class RegisterPage(BasePage):
    PATH = "/register"

    def __init__(self, page):
        super().__init__(page)
        self.name = page.get_by_label("Full name")
        self.email = page.get_by_label("Email")
        self.password = page.get_by_label("Password", exact=True)
        self.confirm = page.get_by_label("Confirm password")
        self.submit = page.get_by_role("button", name="Create account")
        self.error = page.get_by_test_id("register-error")

    def register(self, name: str, email: str, password: str, confirm: str | None = None):
        self.name.fill(name)
        self.email.fill(email)
        self.password.fill(password)
        self.confirm.fill(password if confirm is None else confirm)
        self.submit.click()
        return self
