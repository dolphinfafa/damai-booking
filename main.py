from src.booking.page_actions import CommonPageActions
from src.config.settings import AppSettings
from src.device.u2_driver import U2Driver
from src.utils.logger import get_logger


def main():
    settings = AppSettings()
    logger = get_logger("main", settings.log_dir)
    driver = U2Driver(serial=settings.android_serial)
    driver.connect()
    logger.info("Connected to Android device")

    actions = CommonPageActions(driver)
    actions.open_settings()
    logger.info("Opened Android settings with uiautomator2")


if __name__ == "__main__":
    main()
