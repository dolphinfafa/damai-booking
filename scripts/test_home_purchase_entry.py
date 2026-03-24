# -*- coding: utf-8 -*-
"""
Click the first visible "购票" entry from Damai home and capture before/after screenshots.
"""

from __future__ import annotations

import datetime
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config.settings import AppSettings
from src.device.u2_driver import U2Driver


KEYWORDS = ["购票"]


def main():
    settings = AppSettings()
    driver = U2Driver(serial=settings.android_serial)
    driver.connect()

    driver.start_app(settings.damai_package, wait_seconds=3.0)
    driver.wait_app(settings.damai_package, timeout=10.0)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    before_path = Path(settings.screenshot_dir) / f"home_purchase_before_{timestamp}.png"
    after_path = Path(settings.screenshot_dir) / f"home_purchase_after_{timestamp}.png"

    driver.screenshot(before_path)
    print(f"before screenshot: {before_path}")
    print(f"current app before click: {driver.current_app()}")

    matches = driver.find_candidates_by_text(
        KEYWORDS, limit=10, package_name=settings.damai_package
    )
    if not matches:
        print("no home purchase entry found")
        return

    target = matches[0]
    print(
        "clicking first purchase entry: "
        f"text={target.text!r} resource={target.resource_name!r} bounds={target.bounds!r}"
    )
    driver.click_element_info(target)
    time.sleep(3.0)

    driver.screenshot(after_path)
    print(f"after screenshot: {after_path}")
    print(f"current app after click: {driver.current_app()}")


if __name__ == "__main__":
    main()
