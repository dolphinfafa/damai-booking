from __future__ import annotations

from src.device.u2_driver import U2Driver


class CommonPageActions:
    def __init__(self, driver: U2Driver):
        self.driver = driver

    def open_settings(self):
        self.driver.start_app("com.android.settings")

    def open_damai(self, package_name: str):
        self.driver.start_app(package_name)

    def tap_center(self):
        width, height = self.driver.get_window_size()
        self.driver.click(width // 2, height // 2)

    def swipe_up(self):
        width, height = self.driver.get_window_size()
        self.driver.swipe(width // 2, int(height * 0.8), width // 2, int(height * 0.3))
