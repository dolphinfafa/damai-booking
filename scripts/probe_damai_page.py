# -*- coding: utf-8 -*-
"""
Probe the current Damai page with uiautomator2.

What it does:
1. Launches Damai and waits for the package to become active.
2. Saves a screenshot and hierarchy dump.
3. Prints visible texts and candidate clickable elements.
4. Prints keyword matches for common booking-related labels.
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


KEYWORDS = [
    "立即购买",
    "立即预订",
    "购票",
    "选座购买",
    "提交订单",
    "确认",
    "票档",
    "数量",
    "观演人",
]

POPUP_CLOSE_IDS = [
    "cn.damai:id/homepage_popup_window_close_btn",
]

SPLASH_SKIP_IDS = [
    "cn.damai:id/homepage_advert_pb",
]


def print_probe_snapshot(driver: U2Driver, settings: AppSettings, label: str):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = Path(settings.screenshot_dir) / f"damai_probe_{label}_{timestamp}.png"
    hierarchy_path = Path(settings.screenshot_dir) / f"damai_probe_{label}_{timestamp}.xml"

    driver.screenshot(screenshot_path)
    driver.dump_hierarchy_to_file(hierarchy_path)

    print(f"screenshot: {screenshot_path}")
    print(f"hierarchy: {hierarchy_path}")

    print("-" * 60)
    print("visible texts:")
    for idx, text in enumerate(
        driver.list_visible_texts(limit=80, package_name=settings.damai_package), start=1
    ):
        print(f"{idx:02d}. {text}")

    print("-" * 60)
    print("candidate clickable elements:")
    for idx, element in enumerate(
        driver.list_clickable_elements(limit=30, package_name=settings.damai_package), start=1
    ):
        print(
            f"{idx:02d}. package={element.package_name!r} "
            f"text={element.text!r} "
            f"resource={element.resource_name!r} "
            f"class={element.class_name!r} "
            f"clickable={element.clickable!r} "
            f"bounds={element.bounds!r}"
        )

    print("-" * 60)
    print("keyword matches:")
    matches = driver.find_candidates_by_text(
        KEYWORDS, limit=20, package_name=settings.damai_package
    )
    if not matches:
        print("no keyword matches found")
    for idx, element in enumerate(matches, start=1):
        print(
            f"{idx:02d}. package={element.package_name!r} "
            f"text={element.text!r} "
            f"resource={element.resource_name!r} "
            f"class={element.class_name!r} "
            f"bounds={element.bounds!r}"
        )

    return screenshot_path, hierarchy_path


def file_md5(path: Path) -> str:
    hasher = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def dismiss_known_popups(driver: U2Driver) -> bool:
    closed_any = False
    for resource_id in POPUP_CLOSE_IDS:
        if driver.click_resource_id(resource_id, timeout=1.0):
            print(f"closed popup via resource id: {resource_id}")
            closed_any = True
            time.sleep(1.0)
        center = driver.get_element_center_by_resource_id(resource_id, timeout=0.5)
        if center is not None:
            driver.adb_tap(center[0], center[1])
            print(f"tapped popup close center via adb: {resource_id} @ {center}")
            closed_any = True
            time.sleep(1.0)
    if closed_any:
        driver.press("back")
        print("sent BACK once after popup close attempts")
        time.sleep(1.0)
    return closed_any


def handle_splash_screen(driver: U2Driver) -> bool:
    current = driver.current_app()
    activity = current.get("activity", "")
    if "Splash" not in activity and "splash" not in activity:
        return False

    print("-" * 60)
    print("splash screen detected")
    changed_any = False
    for resource_id in SPLASH_SKIP_IDS:
        if driver.click_resource_id(resource_id, timeout=1.0):
            print(f"clicked splash skip via resource id: {resource_id}")
            changed_any = True
            time.sleep(1.0)
        center = driver.get_element_center_by_resource_id(resource_id, timeout=0.5)
        if center is not None:
            driver.adb_tap(center[0], center[1])
            print(f"tapped splash skip center via adb: {resource_id} @ {center}")
            changed_any = True
            time.sleep(1.0)

    if not changed_any:
        print("no splash skip control clicked, waiting for transition")
        time.sleep(4.0)

    return True


def main():
    settings = AppSettings()
    driver = U2Driver(serial=settings.android_serial, adb_path=settings.adb_path)
    driver.connect()

    print("=" * 60)
    print("Damai page probe")
    print("=" * 60)

    driver.start_app(settings.damai_package, wait_seconds=3.0)
    active = driver.wait_app(settings.damai_package, timeout=10.0)
    print(f"app active: {active}")
    print(f"current app: {driver.current_app()}")

    handle_splash_screen(driver)
    print(f"current app after splash handling: {driver.current_app()}")

    before_screenshot, _ = print_probe_snapshot(driver, settings, "before")

    if dismiss_known_popups(driver):
        print("-" * 60)
        print("re-probing after popup dismissal")
        driver.wait_app(settings.damai_package, timeout=5.0)
        after_screenshot, _ = print_probe_snapshot(driver, settings, "after_popup_close")
        print("-" * 60)
        print("snapshot comparison:")
        print(f"before md5: {file_md5(before_screenshot)}")
        print(f"after  md5: {file_md5(after_screenshot)}")


if __name__ == "__main__":
    main()
