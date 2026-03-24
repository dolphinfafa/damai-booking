from __future__ import annotations

import re
import shutil
import subprocess
import time
from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import uiautomator2 as u2
from uiautomator2.exceptions import UiObjectNotFoundError


@dataclass
class UiElementInfo:
    package_name: str | None
    text: str | None
    resource_name: str | None
    class_name: str | None
    bounds: dict[str, Any] | None
    clickable: bool | None


class U2Driver:
    """Thin wrapper around uiautomator2 so upper layers are not SDK-bound."""

    def __init__(self, serial: str | None = None, adb_path: str | None = None):
        self.serial = serial
        self.device = None
        self.adb_executable = self._resolve_adb_executable(adb_path)

    def _resolve_adb_executable(self, configured_adb_path: str | None = None) -> str:
        if configured_adb_path and Path(configured_adb_path).exists():
            return configured_adb_path

        adb_path = shutil.which("adb")
        if adb_path:
            return adb_path

        local_appdata = os.getenv("LOCALAPPDATA")
        user_profile = os.getenv("USERPROFILE")
        candidates = [
            Path("F:/platform-tools/adb.exe"),
            Path("C:/platform-tools/adb.exe"),
            Path("C:/Android/platform-tools/adb.exe"),
        ]
        if local_appdata:
            candidates.append(Path(local_appdata) / "Android" / "Sdk" / "platform-tools" / "adb.exe")
        if user_profile:
            candidates.append(
                Path(user_profile) / "AppData" / "Local" / "Android" / "Sdk" / "platform-tools" / "adb.exe"
            )

        for candidate in candidates:
            if candidate.exists():
                return str(candidate)
        return "adb"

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

    def dump_hierarchy_to_file(self, target_path: str | Path) -> Path:
        target = Path(target_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.dump_hierarchy(), encoding="utf-8")
        return target

    def shell(self, command: str):
        return self.ensure_connected().shell(command)

    def adb_shell(self, command: str) -> subprocess.CompletedProcess[str]:
        args = [self.adb_executable]
        if self.serial:
            args.extend(["-s", self.serial])
        args.extend(["shell", command])
        return subprocess.run(args, capture_output=True, text=True, check=False)

    def _is_inject_permission_error(self, exc: Exception) -> bool:
        message = str(exc)
        return "INJECT_EVENTS" in message or "java.lang.SecurityException" in message

    def _center_from_bounds(self, bounds: dict[str, Any]) -> tuple[int, int]:
        left = int(bounds["left"])
        top = int(bounds["top"])
        right = int(bounds["right"])
        bottom = int(bounds["bottom"])
        return (left + right) // 2, (top + bottom) // 2

    def adb_tap(self, x: int, y: int):
        self.adb_shell(f"input tap {x} {y}")

    def adb_swipe(self, sx: int, sy: int, ex: int, ey: int, duration: float = 0.2):
        duration_ms = max(1, int(duration * 1000))
        self.adb_shell(f"input swipe {sx} {sy} {ex} {ey} {duration_ms}")

    def adb_keyevent(self, key: str):
        key_map = {
            "enter": "KEYCODE_ENTER",
            "back": "KEYCODE_BACK",
            "home": "KEYCODE_HOME",
            "search": "KEYCODE_SEARCH",
            "menu": "KEYCODE_MENU",
        }
        resolved = key_map.get(key.lower(), key)
        self.adb_shell(f"input keyevent {resolved}")

    def click_bounds(self, bounds: dict[str, Any]):
        x, y = self._center_from_bounds(bounds)
        self.click(x, y)

    def click_element_info(self, element: UiElementInfo) -> bool:
        if not element.bounds:
            return False
        self.click_bounds(element.bounds)
        return True

    def click(self, x: int, y: int):
        device = self.ensure_connected()
        try:
            device.click(x, y)
        except Exception as exc:
            if not self._is_inject_permission_error(exc):
                raise
            self.adb_tap(x, y)

    def swipe(self, sx: int, sy: int, ex: int, ey: int, duration: float = 0.2):
        device = self.ensure_connected()
        try:
            device.swipe(sx, sy, ex, ey, duration=duration)
        except Exception as exc:
            if not self._is_inject_permission_error(exc):
                raise
            self.adb_swipe(sx, sy, ex, ey, duration=duration)

    def press(self, key: str):
        device = self.ensure_connected()
        try:
            device.press(key)
        except Exception as exc:
            if not self._is_inject_permission_error(exc):
                raise
            self.adb_keyevent(key)

    def send_keys(self, text: str, clear: bool = True):
        device = self.ensure_connected()
        try:
            device.send_keys(text, clear=clear)
        except Exception:
            if not clear:
                raise
            device.send_keys(text, clear=False)

    def find_by_text(self, text: str):
        return self.ensure_connected()(text=text)

    def find_by_resource_id(self, resource_id: str):
        return self.ensure_connected()(resourceId=resource_id)

    def click_text(self, text: str, timeout: float = 5.0) -> bool:
        obj = self.find_by_text(text)
        if not obj.wait(timeout=timeout):
            return False
        try:
            info = obj.info or {}
        except UiObjectNotFoundError:
            return False
        bounds = info.get("bounds")
        if not bounds:
            return False
        x, y = self._center_from_bounds(bounds)
        self.click(x, y)
        return True

    def click_resource_id(self, resource_id: str, timeout: float = 5.0) -> bool:
        obj = self.find_by_resource_id(resource_id)
        if not obj.wait(timeout=timeout):
            return False
        try:
            info = obj.info or {}
        except UiObjectNotFoundError:
            return False
        bounds = info.get("bounds")
        if not bounds:
            return False
        x, y = self._center_from_bounds(bounds)
        self.click(x, y)
        return True

    def get_element_center_by_resource_id(
        self, resource_id: str, timeout: float = 5.0
    ) -> tuple[int, int] | None:
        obj = self.find_by_resource_id(resource_id)
        if not obj.wait(timeout=timeout):
            return None
        try:
            info = obj.info or {}
        except UiObjectNotFoundError:
            return None
        bounds = info.get("bounds")
        if not bounds:
            return None
        return self._center_from_bounds(bounds)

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

    def wait_app(self, package_name: str, timeout: float = 10.0, interval: float = 0.5) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            current = self.current_app()
            if current.get("package") == package_name:
                return True
            time.sleep(interval)
        return False

    def wait_text(self, text: str, timeout: float = 10.0) -> bool:
        return bool(self.find_by_text(text).wait(timeout=timeout))

    def find_candidates_by_text(
        self, keywords: list[str], limit: int = 30, package_name: str | None = None
    ) -> list[UiElementInfo]:
        valid_keywords = [item for item in keywords if item]
        if not valid_keywords:
            return []
        pattern = re.compile("|".join(re.escape(item) for item in valid_keywords), re.IGNORECASE)
        matches: list[UiElementInfo] = []
        for element in self.list_clickable_elements(limit=200, package_name=package_name):
            if element.text and pattern.search(element.text):
                matches.append(element)
            if len(matches) >= limit:
                break
        return matches

    def find_click_target_by_text(
        self,
        text: str,
        package_name: str | None = None,
        excluded_resource_ids: set[str] | None = None,
    ) -> UiElementInfo | None:
        return self._find_click_target(
            matcher=lambda node: (node.attrib.get("text") or "").strip() == text,
            package_name=package_name,
            excluded_resource_ids=excluded_resource_ids,
        )

    def find_click_target_by_text_contains(
        self,
        text: str,
        package_name: str | None = None,
        excluded_resource_ids: set[str] | None = None,
    ) -> UiElementInfo | None:
        return self._find_click_target(
            matcher=lambda node: text in (node.attrib.get("text") or "").strip(),
            package_name=package_name,
            excluded_resource_ids=excluded_resource_ids,
        )

    def find_click_target_by_resource_id(
        self, resource_id: str, package_name: str | None = None
    ) -> UiElementInfo | None:
        return self._find_click_target(
            matcher=lambda node: node.attrib.get("resource-id") == resource_id,
            package_name=package_name,
        )

    def _find_click_target(
        self,
        matcher,
        package_name: str | None = None,
        excluded_resource_ids: set[str] | None = None,
    ) -> UiElementInfo | None:
        hierarchy = self.dump_hierarchy()
        root = ET.fromstring(hierarchy)
        parent_map = {child: parent for parent in root.iter() for child in parent}

        for node in root.iter():
            if not matcher(node):
                continue
            if package_name is not None and node.attrib.get("package") != package_name:
                continue

            current = node
            while current is not None:
                if package_name is not None and current.attrib.get("package") != package_name:
                    current = parent_map.get(current)
                    continue
                if excluded_resource_ids and current.attrib.get("resource-id") in excluded_resource_ids:
                    current = parent_map.get(current)
                    continue
                if current.attrib.get("clickable") == "true":
                    return UiElementInfo(
                        package_name=current.attrib.get("package"),
                        text=current.attrib.get("text"),
                        resource_name=current.attrib.get("resource-id"),
                        class_name=current.attrib.get("class"),
                        bounds=self._parse_xml_bounds(current.attrib.get("bounds")),
                        clickable=True,
                    )
                current = parent_map.get(current)
        return None

    def _parse_xml_bounds(self, raw_bounds: str | None) -> dict[str, int] | None:
        if not raw_bounds:
            return None
        match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", raw_bounds)
        if not match:
            return None
        left, top, right, bottom = map(int, match.groups())
        return {
            "left": left,
            "top": top,
            "right": right,
            "bottom": bottom,
        }

    def list_visible_texts(self, limit: int = 200, package_name: str | None = None) -> list[str]:
        hierarchy = self.dump_hierarchy()
        root = ET.fromstring(hierarchy)
        seen: list[str] = []
        for node in root.iter():
            if package_name is not None and node.attrib.get("package") != package_name:
                continue
            text = (node.attrib.get("text") or "").strip()
            if text and text not in seen:
                seen.append(text)
            if len(seen) >= limit:
                break
        return seen

    def list_clickable_elements(
        self, limit: int = 30, package_name: str | None = None
    ) -> list[UiElementInfo]:
        d = self.ensure_connected()
        nodes = d.xpath(
            "//*[@clickable='true' or @long-clickable='true' or string-length(@text) > 0]"
        ).all()
        results: list[UiElementInfo] = []
        for node in nodes[:limit]:
            info = node.info or {}
            node_package = info.get("packageName")
            if package_name is not None and node_package != package_name:
                continue
            results.append(
                UiElementInfo(
                    package_name=node_package,
                    text=info.get("text"),
                    resource_name=info.get("resourceName"),
                    class_name=info.get("className"),
                    bounds=info.get("bounds"),
                    clickable=info.get("clickable"),
                )
            )
        return results
