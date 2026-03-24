# -*- coding: utf-8 -*-
"""
Launch Damai via uiautomator2 and save a screenshot.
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
    driver.connect()

    driver.start_app(settings.damai_package, wait_seconds=3.0)
    current = driver.current_app()

    shot_name = f"damai_u2_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    shot_path = Path(settings.screenshot_dir) / shot_name
    driver.screenshot(shot_path)

    print("=" * 60)
    print("launch damai with uiautomator2")
    print("=" * 60)
    print(f"current app: {current}")
    print(f"screenshot saved: {shot_path}")


if __name__ == "__main__":
    main()
