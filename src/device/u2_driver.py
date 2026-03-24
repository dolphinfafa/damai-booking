from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import uiautomator2 as u2


@dataclass
class UiElementInfo:
    text: str | None
    resource_name: str | None
    class_name: str | None
    bounds: dict[str, Any] | None
    clickable: bool | None


class U2Driver:
    """Thin wrapper around uiautomator2 so upper layers are not SDK-bound."""

    def __init__(self, serial: str | None = None):
        self.serial = serial
        self.device = None

    def connect(self):
        self.device = u2.connect(self.serial) if self.serial else u2.connect()
        return self.device

    def ensure_connected(self):
        if self.device is None:
            self.connect()
        return self.device

    def device_info(self) -> dict[str, Any]:
        return self.ensure_connected().info

    def current_app(self) -> dict[str, Any]:
        return self.ensure_connected().app_current()

    def start_app(self, package_name: str, wait_seconds: float = 3.0):
        d = self.ensure_connected()
        d.app_start(package_name)
        if wait_seconds > 0:
            time.sleep(wait_seconds)

    def stop_app(self, package_name: str):
        self.ensure_connected().app_stop(package_name)

    def screenshot(self, target_path: str | Path):
        target = Path(target_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        self.ensure_connected().screenshot(str(target))
        return target

    def dump_hierarchy(self) -> str:
        return self.ensure_connected().dump_hierarchy()

    def click(self, x: int, y: int):
        self.ensure_connected().click(x, y)

    def swipe(self, sx: int, sy: int, ex: int, ey: int, duration: float = 0.2):
        self.ensure_connected().swipe(sx, sy, ex, ey, duration=duration)

    def press(self, key: str):
        self.ensure_connected().press(key)

    def find_by_text(self, text: str):
        return self.ensure_connected()(text=text)

    def click_text(self, text: str, timeout: float = 5.0) -> bool:
        obj = self.find_by_text(text)
        if not obj.wait(timeout=timeout):
            return False
        obj.click()
        return True

    def element_exists(self, *, text: str | None = None, resource_id: str | None = None) -> bool:
        d = self.ensure_connected()
        selector = {}
        if text is not None:
            selector["text"] = text
        if resource_id is not None:
            selector["resourceId"] = resource_id
        return d(**selector).exists

    def get_window_size(self) -> tuple[int, int]:
        info = self.device_info()
        return int(info["displayWidth"]), int(info["displayHeight"])

    def list_clickable_elements(self, limit: int = 30) -> list[UiElementInfo]:
        d = self.ensure_connected()
        nodes = d.xpath(
            "//*[@clickable='true' or @long-clickable='true' or string-length(@text) > 0]"
        ).all()
        results: list[UiElementInfo] = []
        for node in nodes[:limit]:
            info = node.info or {}
            results.append(
                UiElementInfo(
                    text=info.get("text"),
                    resource_name=info.get("resourceName"),
                    class_name=info.get("className"),
                    bounds=info.get("bounds"),
                    clickable=info.get("clickable"),
                )
            )
        return results
