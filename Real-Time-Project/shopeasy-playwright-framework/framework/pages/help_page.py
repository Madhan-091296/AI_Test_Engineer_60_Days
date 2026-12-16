from framework.pages.base_page import BasePage


class HelpPage(BasePage):
    PATH = "/help"

    def __init__(self, page):
        super().__init__(page)
        self.widget = page.frame_locator("iframe[title='Help assistant']")   # the assistant lives in an iframe
        self.question = self.widget.get_by_label("Your question")
        self.ask_button = self.widget.get_by_role("button", name="Ask")
        self.answer = self.widget.get_by_test_id("widget-answer")
        self.terms_link = page.get_by_role("link", name="Terms and conditions")

    def ask(self, question: str):
        self.question.fill(question)
        self.ask_button.click()
        return self

    def faq(self, question: str):
        return self.page.locator("details").filter(has_text=question)
