# -*- coding: utf-8 -*-
"""
uiautomator2 minimal connection probe.
"""

from __future__ import annotations

import datetime
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config.settings import AppSettings
from src.device.u2_driver import U2Driver


def main():
    settings = AppSettings()
    driver = U2Driver(serial=settings.android_serial, adb_path=settings.adb_path)
    device = driver.connect()

    print("=" * 60)
    print("uiautomator2 connection probe")
    print("=" * 60)
    print("device info:")
    print(device.info)

    driver.start_app(settings.settings_package, wait_seconds=2.0)
    print("current app:")
    print(driver.current_app())

    shot_name = f"u2_probe_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    shot_path = Path(settings.screenshot_dir) / shot_name
    driver.screenshot(shot_path)
    print(f"screenshot saved: {shot_path}")

    print("sample elements:")
    elements = driver.list_clickable_elements(limit=15)
    for idx, element in enumerate(elements, start=1):
        print(
            f"{idx:02d}. text={element.text!r} "
            f"resource={element.resource_name!r} "
            f"class={element.class_name!r} "
            f"clickable={element.clickable!r} "
            f"bounds={element.bounds!r}"
        )


if __name__ == "__main__":
    main()
