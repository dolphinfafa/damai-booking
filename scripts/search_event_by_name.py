# -*- coding: utf-8 -*-
"""
Search a Damai event by name and try to open its detail page.

Usage:
    python scripts/search_event_by_name.py "谢霆锋进化演唱会"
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
from src.device.u2_driver import U2Driver, UiElementInfo


SPLASH_SKIP_IDS = [
    "cn.damai:id/homepage_advert_pb",
]

SEARCH_KEYWORDS = ["搜索"]
SEARCH_ENTRY_IDS = [
    "cn.damai:id/homepage_header_search_layout",
    "cn.damai:id/homepage_header_search",
    "cn.damai:id/channel_header_search",
]
SEARCH_RESULT_EXCLUDED_IDS = {
    "cn.damai:id/header_search_v2_input",
    "cn.damai:id/header_search_v2_input_delete",
    "cn.damai:id/pioneer_homepage_header_search_btn",
}

def handle_splash_screen(driver: U2Driver):
    current = driver.current_app()
    activity = current.get("activity", "")
    if "Splash" not in activity and "splash" not in activity:
        return

    print("splash screen detected")
    for resource_id in SPLASH_SKIP_IDS:
        if driver.click_resource_id(resource_id, timeout=1.0):
            print(f"clicked splash skip via resource id: {resource_id}")
            time.sleep(1.0)
            return
        center = driver.get_element_center_by_resource_id(resource_id, timeout=0.5)
        if center is not None:
            driver.adb_tap(center[0], center[1])
            print(f"tapped splash skip center via adb: {resource_id} @ {center}")
            time.sleep(1.0)
            return

    print("no splash control clicked, waiting for transition")
    time.sleep(4.0)


def save_snapshot(driver: U2Driver, settings: AppSettings, label: str) -> Path:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(settings.screenshot_dir) / f"{label}_{timestamp}.png"
    driver.screenshot(path)
    print(f"{label} screenshot: {path}")
    return path


def save_hierarchy(driver: U2Driver, settings: AppSettings, label: str) -> Path:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(settings.screenshot_dir) / f"{label}_{timestamp}.xml"
    driver.dump_hierarchy_to_file(path)
    print(f"{label} hierarchy: {path}")
    return path


def print_visible_texts(driver: U2Driver, settings: AppSettings, limit: int = 80):
    print("visible texts:")
    for idx, text in enumerate(
        driver.list_visible_texts(limit=limit, package_name=settings.damai_package), start=1
    ):
        print(f"{idx:02d}. {text}")


def ensure_homepage(driver: U2Driver, settings: AppSettings, max_back: int = 4):
    for _ in range(max_back):
        current = driver.current_app()
        if current.get("activity") == ".homepage.MainActivity":
            return
        driver.press("back")
        time.sleep(1.5)
    print(f"activity after ensure_homepage attempts: {driver.current_app()}")


def open_search(driver: U2Driver) -> bool:
    for resource_id in SEARCH_ENTRY_IDS:
        entry = driver.find_click_target_by_resource_id(resource_id, package_name="cn.damai")
        if entry and driver.click_element_info(entry):
            print(f"opened search via resource entry: {resource_id}")
            time.sleep(2.0)
            return True
        center = driver.get_element_center_by_resource_id(resource_id, timeout=0.5)
        if center is not None:
            driver.adb_tap(center[0], center[1])
            print(f"opened search via resource center: {resource_id} @ {center}")
            time.sleep(2.0)
            return True
    if driver.click_text("??", timeout=2.0):
        print("opened search via text")
        time.sleep(2.0)
        return True

    candidates = driver.find_candidates_by_text(SEARCH_KEYWORDS, limit=5, package_name="cn.damai")
    for element in candidates:
        if driver.click_element_info(element):
            print(f"opened search via candidate element: {element}")
            time.sleep(2.0)
            return True
    return False

def enter_keyword(driver: U2Driver, keyword: str):
    driver.click_resource_id("cn.damai:id/homepage_header_search_layout", timeout=1.0)
    time.sleep(0.5)
    driver.send_keys(keyword, clear=True)
    time.sleep(1.0)
    if driver.element_exists(text=keyword):
        print("search field updated with target keyword")
    else:
        print("search field did not reflect target keyword yet")
    if not driver.click_resource_id("cn.damai:id/pioneer_homepage_header_search_btn", timeout=1.0):
        driver.click_text("搜索", timeout=1.0)
        driver.press("enter")
    print(f"submitted search keyword: {keyword}")
    time.sleep(3.0)


def find_best_match(driver: U2Driver, event_name: str) -> UiElementInfo | None:
    exact_click_target = driver.find_click_target_by_text(
        event_name,
        package_name="cn.damai",
        excluded_resource_ids=SEARCH_RESULT_EXCLUDED_IDS,
    )
    if exact_click_target:
        return exact_click_target

    compact = event_name.replace(" ", "")
    city_name = compact.split("•", 1)[0] if "•" in compact else ""
    tour_hint = compact
    if "•" in tour_hint:
        tour_hint = tour_hint.split("•", 1)[1]
    if "-" in tour_hint:
        tour_hint = tour_hint.rsplit("-", 1)[0]

    for hint in [tour_hint, "谢霆锋进化演唱会", "EvolutionNicLive谢霆锋进化演唱会", city_name]:
        if not hint:
            continue
        contained_target = driver.find_click_target_by_text_contains(
            hint,
            package_name="cn.damai",
            excluded_resource_ids=SEARCH_RESULT_EXCLUDED_IDS,
        )
        if contained_target:
            return contained_target

    matches = driver.find_candidates_by_text([event_name], limit=20, package_name="cn.damai")
    matches = [m for m in matches if m.resource_name not in SEARCH_RESULT_EXCLUDED_IDS]
    if matches:
        return matches[0]

    # Fallback: use the first two words of the query as a looser match.
    short_terms = [compact[:4], compact[:6]]
    fallback = driver.find_candidates_by_text(short_terms, limit=20, package_name="cn.damai")
    fallback = [m for m in fallback if m.resource_name not in SEARCH_RESULT_EXCLUDED_IDS]
    return fallback[0] if fallback else None


def main():
    if len(sys.argv) < 2:
        print('usage: python scripts/search_event_by_name.py "演唱会名称"')
        sys.exit(2)

    event_name = sys.argv[1].strip()
    settings = AppSettings()
    driver = U2Driver(serial=settings.android_serial, adb_path=settings.adb_path)
    driver.connect()

    print("=" * 60)
    print("Damai event search")
    print("=" * 60)
    print(f"target event: {event_name}")

    driver.start_app(settings.damai_package, wait_seconds=3.0)
    driver.wait_app(settings.damai_package, timeout=10.0)
    print(f"current app before splash handling: {driver.current_app()}")

    handle_splash_screen(driver)
    print(f"current app after splash handling: {driver.current_app()}")

    ensure_homepage(driver, settings)
    print(f"current app after ensure_homepage: {driver.current_app()}")

    save_snapshot(driver, settings, "search_home")
    save_hierarchy(driver, settings, "search_home")

    current_activity = driver.current_app().get("activity", "")
    allow_direct_match = "SearchActivity" in current_activity or "search" in current_activity.lower()

    direct_match = find_best_match(driver, event_name) if allow_direct_match else None
    if direct_match:
        print(
            "found target event on current page, opening directly: "
            f"text={direct_match.text!r} resource={direct_match.resource_name!r} "
            f"bounds={direct_match.bounds!r}"
        )
        driver.click_element_info(direct_match)
        time.sleep(3.0)
        save_snapshot(driver, settings, "event_detail_direct")
        save_hierarchy(driver, settings, "event_detail_direct")
        print(f"current app after opening event: {driver.current_app()}")
        print("visible texts on current page:")
        print_visible_texts(driver, settings)
        return

    if not open_search(driver):
        print("failed to open search page")
        print_visible_texts(driver, settings)
        return

    save_snapshot(driver, settings, "search_page")
    save_hierarchy(driver, settings, "search_page")
    enter_keyword(driver, event_name)
    save_snapshot(driver, settings, "search_results")
    save_hierarchy(driver, settings, "search_results")

    match = find_best_match(driver, event_name)
    if not match:
        print("no matching event found in visible results")
        print_visible_texts(driver, settings)
        return

    print(
        "opening matched event: "
        f"text={match.text!r} resource={match.resource_name!r} bounds={match.bounds!r}"
    )
    driver.click_element_info(match)
    time.sleep(3.0)

    save_snapshot(driver, settings, "event_detail")
    save_hierarchy(driver, settings, "event_detail")
    print(f"current app after opening event: {driver.current_app()}")
    print("visible texts on current page:")
    print_visible_texts(driver, settings)


if __name__ == "__main__":
    main()


