# -*- coding: utf-8 -*-
"""
Validate whether direct adb shell input can really operate the phone.

Usage:
    python scripts/test_direct_adb_input.py
"""

from __future__ import annotations

import datetime
import hashlib
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config.settings import AppSettings
from src.device.u2_driver import U2Driver


def md5_file(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def main():
    settings = AppSettings()
    driver = U2Driver(serial=settings.android_serial, adb_path=settings.adb_path)
    driver.connect()

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    before = Path(settings.screenshot_dir) / f"adb_probe_before_{timestamp}.png"
    after_tap = Path(settings.screenshot_dir) / f"adb_probe_after_tap_{timestamp}.png"
    after_swipe = Path(settings.screenshot_dir) / f"adb_probe_after_swipe_{timestamp}.png"

    print("=" * 60)
    print("Direct adb input probe")
    print("=" * 60)
    print(f"adb executable: {driver.adb_executable}")

    driver.start_app(settings.settings_package, wait_seconds=2.0)
    print(f"current app: {driver.current_app()}")

    width, height = driver.get_window_size()
    print(f"window size: {width}x{height}")

    driver.screenshot(before)
    print(f"before screenshot: {before}")

    tap_x = width // 2
    tap_y = int(height * 0.45)
    tap_result = driver.adb_shell(f"input tap {tap_x} {tap_y}")
    print(f"adb tap: ({tap_x}, {tap_y})")
    print(f"tap returncode: {tap_result.returncode}")
    print(f"tap stdout: {tap_result.stdout.strip()!r}")
    print(f"tap stderr: {tap_result.stderr.strip()!r}")
    time.sleep(2.0)

    driver.screenshot(after_tap)
    print(f"after tap screenshot: {after_tap}")

    swipe_start_y = int(height * 0.80)
    swipe_end_y = int(height * 0.35)
    swipe_result = driver.adb_shell(
        f"input swipe {width // 2} {swipe_start_y} {width // 2} {swipe_end_y} 400"
    )
    print(f"adb swipe: ({width // 2}, {swipe_start_y}) -> ({width // 2}, {swipe_end_y})")
    print(f"swipe returncode: {swipe_result.returncode}")
    print(f"swipe stdout: {swipe_result.stdout.strip()!r}")
    print(f"swipe stderr: {swipe_result.stderr.strip()!r}")
    time.sleep(2.0)

    driver.screenshot(after_swipe)
    print(f"after swipe screenshot: {after_swipe}")

    before_md5 = md5_file(before)
    after_tap_md5 = md5_file(after_tap)
    after_swipe_md5 = md5_file(after_swipe)

    print(f"before md5: {before_md5}")
    print(f"after tap md5: {after_tap_md5}")
    print(f"after swipe md5: {after_swipe_md5}")
    print(f"tap changed screen: {before_md5 != after_tap_md5}")
    print(f"swipe changed screen: {after_tap_md5 != after_swipe_md5}")


if __name__ == "__main__":
    main()
