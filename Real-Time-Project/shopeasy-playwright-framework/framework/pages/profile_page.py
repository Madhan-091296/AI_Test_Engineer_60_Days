from framework.pages.base_page import BasePage


class ProfilePage(BasePage):
    PATH = "/profile"

    def __init__(self, page):
        super().__init__(page)
        self.photo_input = page.get_by_label("Profile photo")
        self.upload_button = page.get_by_role("button", name="Upload")
        self.message = page.get_by_test_id("upload-message")
        self.avatar = page.get_by_test_id("avatar")

    def upload(self, file):
        """file: a path, or {"name": ..., "mimeType": ..., "buffer": bytes} for a file made in memory."""
        self.photo_input.set_input_files(file)
        self.upload_button.click()
        return self
