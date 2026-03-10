# -*- coding: utf-8 -*-
"""
HID 输入链路最小验证（AIBote）
==============================
目的：
1. 显式初始化 Windows HID 驱动（WinBotMain._build + init_hid）。
2. 在 Android 侧执行 init_hid(win_driver)。
3. 用 hid_click / hid_swipe 操作系统设置页，并通过截图哈希判断是否生效。

运行：
  conda activate damai-booking
  python scripts/test_hid_control.py
"""

import datetime
import hashlib
import os
import socket
import sys
import time
import traceback

try:
    from PyAibote import AndroidBotMain, WinBotMain
except ImportError:
    print("[ERROR] 未检测到 PyAibote，请先安装依赖")
    print("  conda activate damai-booking")
    print("  pip install PyAibote -i https://pypi.tuna.tsinghua.edu.cn/simple")
    sys.exit(1)


ANDROID_LISTEN_PORT = 16678
WIN_HID_DRIVER_PORT = 56668
SETTINGS_PACKAGE = "com.android.settings"
SCREENSHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "screenshots"
)

WIN_DRIVER = None


def log(level: str, msg: str):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{level}] {ts} {msg}", flush=True)


def ensure_screenshots_dir():
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


def file_md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except Exception:
        return "无法自动获取，请执行 ipconfig 查看"


def build_win_hid_driver():
    """
    初始化 Windows HID 驱动。
    注意：需要 WindowsDriver.exe 可执行且可被调用。
    """
    try:
        driver = WinBotMain._build("127.0.0.1", WIN_HID_DRIVER_PORT, Debug=True)
        ok = driver.init_hid()
        log("INFO", f"Windows driver init_hid: {ok}")
        return driver if ok else None
    except Exception:
        log("ERROR", f"初始化 Windows HID 驱动失败：\n{traceback.format_exc()}")
        return None


class HidProbe(AndroidBotMain):
    def _save_shot(self, name_prefix: str) -> str:
        ensure_screenshots_dir()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name_prefix}_{ts}.png"
        local_path = os.path.join(SCREENSHOTS_DIR, filename)
        remote_path = self.save_screenshot(filename)
        if not remote_path:
            raise RuntimeError("save_screenshot 返回空")
        if not self.pull_file(remote_path, local_path):
            raise RuntimeError(f"pull_file 失败：{remote_path}")
        return local_path

    def script_main(self):
        log("INFO", "=" * 56)
        log("INFO", "HID 输入链路验证开始")
        log("INFO", "=" * 56)
        try:
            if WIN_DRIVER is None:
                raise RuntimeError(
                    "WIN_DRIVER 未初始化。请先确认 WindowsDriver.exe 可启动并完成 init_hid。"
                )

            hid_ok = self.init_hid(WIN_DRIVER)
            log("INFO", f"Android init_hid(WIN_DRIVER): {hid_ok}")
            if not hid_ok:
                raise RuntimeError(
                    "Android init_hid 失败。通常是手机 HID/accessory 未激活或数据线/授权异常。"
                )

            size = self.get_window_size()
            if not size:
                raise RuntimeError("get_window_size 返回空")
            width, height = int(size["width"]), int(size["height"])
            log("INFO", f"窗口尺寸：{width}x{height}")

            started = self.start_app(SETTINGS_PACKAGE)
            log("INFO", f"启动系统设置：{started!r}")
            time.sleep(2)

            before = self._save_shot("hid_before")
            log("INFO", f"前置截图：{before}")

            c = self.hid_click((width // 2, int(height * 0.45)))
            log("INFO", f"hid_click 返回：{c!r}")
            time.sleep(1)

            s = self.hid_swipe(
                (width // 2, int(height * 0.80)),
                (width // 2, int(height * 0.35)),
                0.3,
            )
            log("INFO", f"hid_swipe 返回：{s!r}")
            time.sleep(1)

            after = self._save_shot("hid_after")
            log("INFO", f"后置截图：{after}")

            md5_before = file_md5(before)
            md5_after = file_md5(after)
            changed = md5_before != md5_after
            log("INFO", f"截图是否变化：{changed}")
            log("INFO", f"before md5={md5_before}")
            log("INFO", f"after  md5={md5_after}")

            if c is True and s is True and changed:
                log("INFO", "HID 控制链路正常")
            elif c is True and s is True and not changed:
                log("WARN", "HID 返回 True 但画面无变化，优先排查手机 HID 授权与系统拦截")
            else:
                log("WARN", "HID 调用返回值异常，优先检查 init_hid 链路与驱动状态")
        except Exception:
            log("ERROR", f"验证失败：\n{traceback.format_exc()}")

        log("INFO", "=" * 56)
        log("INFO", "HID 输入链路验证结束")
        log("INFO", "=" * 56)


if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 56)
    print("AIBote HID 输入链路验证")
    print(f"本机 IP: {local_ip}")
    print(f"Android 监听端口: {ANDROID_LISTEN_PORT}")
    print(f"Windows HID 驱动端口: {WIN_HID_DRIVER_PORT}")
    print("=" * 56)

    WIN_DRIVER = build_win_hid_driver()
    if WIN_DRIVER is None:
        print("[ERROR] 无法初始化 Windows HID 驱动，脚本退出。")
        sys.exit(2)

    HidProbe.execute("0.0.0.0", ANDROID_LISTEN_PORT)
