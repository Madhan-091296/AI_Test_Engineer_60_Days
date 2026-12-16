from framework.pages.base_page import BasePage


class ProductPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.name = page.get_by_test_id("product-name")
        self.price = page.get_by_test_id("product-price")
        self.stock = page.get_by_test_id("stock")
        self.final_sale = page.get_by_test_id("final-sale")
        self.quantity = page.get_by_label("Quantity")
        self.add_button = page.get_by_role("button", name="Add to cart")
        self.rating = page.get_by_test_id("rating")
        self.reviews = page.get_by_test_id("review-list").get_by_role("listitem")
        self.review_rating = page.get_by_label("Rating")
        self.review_comment = page.get_by_label("Comment")
        self.review_submit = page.get_by_role("button", name="Submit review")
        self.review_message = page.get_by_test_id("review-message")

    def open_id(self, product_id: int):
        self.page.goto(f"/products/{product_id}")
        return self

    def add_to_cart(self, quantity: int = 1):
        self.quantity.fill(str(quantity))
        self.add_button.click()
        return self

    def write_review(self, rating: int | None, comment: str):
        if rating is not None:
            self.review_rating.select_option(str(rating))
        self.review_comment.fill(comment)
        self.review_submit.click()
        return self
