"""Help centre (an iframe and a new tab), and the layout on a phone."""
import pytest
from playwright.sync_api import Browser, expect

from framework.pages.help_page import HelpPage
from framework.pages.products_page import ProductsPage

pytestmark = pytest.mark.ui


@pytest.mark.parametrize("question, answer", [
    ("How long does delivery take?", "Express costs Rs 149"),
    ("Can I return a jacket?", "within 14 days of delivery"),
    ("Do you sell gift cards?", "Sorry, I can only answer"),
])
def test_help_assistant_in_the_iframe(page, question, answer):
    help_page = HelpPage(page).open().ask(question)
    expect(help_page.answer).to_contain_text(answer)


def test_faq_opens(page):
    faq = HelpPage(page).open().faq("Which coupons can I use?")
    faq.locator("summary").click()
    expect(faq).to_have_attribute("open", "")
    expect(faq).to_contain_text("FIRST10")


def test_terms_open_in_a_new_tab(page):
    help_page = HelpPage(page).open()
    with page.expect_popup() as popup:
        help_page.terms_link.click()
    expect(popup.value.get_by_role("heading", name="Terms and conditions")).to_be_visible()
    expect(page).to_have_title("Help | ShopEasy")                   # the first tab did not move


def test_phone_layout_has_a_menu_button(playwright, browser: Browser, base_url):
    context = browser.new_context(**playwright.devices["iPhone 13"], base_url=base_url)
    page = context.new_page()
    products = ProductsPage(page).open()
    expect(page.get_by_role("link", name="Help")).to_be_hidden()      # the menu is closed
    products.header.menu_button.tap()
    expect(page.get_by_role("link", name="Help")).to_be_visible()
    lefts = {round(card.bounding_box()["x"]) for card in products.cards.all()}
    assert len(lefts) == 1, "products should be in one column on a phone"
    context.close()
