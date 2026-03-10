# -*- coding: utf-8 -*-
"""
最小可操作性验证脚本（AIBote）
================================
用途：
1. 验证手机已连接后，PC 端是否具备“输入控制能力”（点击/滑动）。
2. 避开大麦场景，先在系统设置页做最小动作，排除业务页面干扰。
3. 通过前后截图哈希变化，给出一个可复现的判断依据。

运行：
  conda activate damai-booking
  python scripts/test_input_control_minimal.py

手机端准备：
  - 打开 AIBote App 并连接到本机 IP:16678
  - 保持手机亮屏
"""

import datetime
import hashlib
import os
import socket
import sys
import time
import traceback

try:
    from PyAibote import AndroidBotMain
except ImportError:
    print("[ERROR] 未检测到 PyAibote，请先安装：")
    print("  conda activate damai-booking")
    print("  pip install PyAibote -i https://pypi.tuna.tsinghua.edu.cn/simple")
    sys.exit(1)


LISTEN_PORT = 16678
SETTINGS_PACKAGE = "com.android.settings"
SCREENSHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "screenshots",
)


def log(level: str, msg: str):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{level}] {ts} {msg}", flush=True)


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except Exception:
        return "无法自动获取，请在终端执行 ipconfig 查看"


def ensure_screenshots_dir():
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


def file_md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


class InputProbe(AndroidBotMain):
    def _call_variants(self, name: str, variants):
        """按多种参数形态调用 API，返回 (是否已调用, 返回值, 使用参数描述)。"""
        if not hasattr(self, name):
            return False, None, "method-missing"
        fn = getattr(self, name)
        for args_desc, args in variants:
            try:
                ret = fn(*args)
                log("INFO", f"调用 {name}{args_desc} 返回：{ret!r}")
                return True, ret, args_desc
            except Exception as e:
                log("WARN", f"{name}{args_desc} 失败：{e}")
        return False, None, "all-variants-failed"

    def _try_click(self, method: str, x: int, y: int):
        variants = [
            (f"({x}, {y})", (x, y)),
            (f"(({x}, {y}),)", ((x, y),)),
        ]
        return self._call_variants(method, variants)

    def _try_swipe(self, method: str, x1: int, y1: int, x2: int, y2: int):
        # PyAibote swipe/hid_swipe 的 duration 单位是秒。
        variants = [
            (f"({x1},{y1},{x2},{y2},0.3)", (x1, y1, x2, y2, 0.3)),
            (f"(({x1},{y1}),({x2},{y2}),0.3)", ((x1, y1), (x2, y2), 0.3)),
            (f"({x1},{y1},{x2},{y2})", (x1, y1, x2, y2)),
        ]
        return self._call_variants(method, variants)

    def _save_local_screenshot(self, label: str) -> str:
        ensure_screenshots_dir()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        remote_name = f"probe_{label}_{ts}.png"
        local_path = os.path.join(SCREENSHOTS_DIR, remote_name)

        remote_path = self.save_screenshot(remote_name)
        if not remote_path:
            raise RuntimeError("save_screenshot 返回空")
        pulled = self.pull_file(remote_path, local_path)
        if not pulled:
            raise RuntimeError(f"pull_file 失败：{remote_path} -> {local_path}")
        return local_path

    def script_main(self):
        log("INFO", "=" * 56)
        log("INFO", "最小可操作性验证开始")
        log("INFO", "=" * 56)

        try:
            size = self.get_window_size()
            if not size:
                raise RuntimeError("get_window_size 返回空，无法继续")
            width, height = int(size["width"]), int(size["height"])
            log("INFO", f"窗口尺寸：{width}x{height}")

            started = self.start_app(SETTINGS_PACKAGE)
            log("INFO", f"启动系统设置 {SETTINGS_PACKAGE}：{started!r}")
            time.sleep(2)

            before = self._save_local_screenshot("before")
            log("INFO", f"前置截图：{before}")

            cx, cy = width // 2, int(height * 0.45)
            sx1, sy1, sx2, sy2 = (
                width // 2,
                int(height * 0.80),
                width // 2,
                int(height * 0.35),
            )

            # 先测普通输入
            c_called, c_ret, c_args = self._try_click("click", cx, cy)
            s_called, s_ret, s_args = self._try_swipe("swipe", sx1, sy1, sx2, sy2)
            log(
                "INFO",
                f"普通输入结果：click(called={c_called}, ret={c_ret!r}, args={c_args}) "
                f"swipe(called={s_called}, ret={s_ret!r}, args={s_args})",
            )
            time.sleep(1)

            # 再测 HID 输入
            hc_called, hc_ret, hc_args = self._try_click("hid_click", cx, cy)
            hs_called, hs_ret, hs_args = self._try_swipe("hid_swipe", sx1, sy1, sx2, sy2)
            log(
                "INFO",
                f"HID 输入结果：hid_click(called={hc_called}, ret={hc_ret!r}, args={hc_args}) "
                f"hid_swipe(called={hs_called}, ret={hs_ret!r}, args={hs_args})",
            )
            time.sleep(1)

            after = self._save_local_screenshot("after")
            log("INFO", f"后置截图：{after}")

            before_md5 = file_md5(before)
            after_md5 = file_md5(after)
            changed = before_md5 != after_md5
            log("INFO", f"截图哈希前后是否变化：{changed}")
            log("INFO", f"before md5={before_md5}")
            log("INFO", f"after  md5={after_md5}")

            any_called = c_called or s_called or hc_called or hs_called
            any_true = (c_ret is True) or (s_ret is True) or (hc_ret is True) or (hs_ret is True)
            if not any_called:
                log("ERROR", "未找到可用点击/滑动 API，优先检查 PyAibote 版本或权限链路")
            elif not changed:
                if (hc_called or hs_called) and ((hc_ret is True) or (hs_ret is True)):
                    log("WARN", "HID 输入返回 True 但画面未变化，优先检查 HID 激活、投屏焦点和系统拦截")
                else:
                    log("WARN", "普通输入未产生画面变化，且 HID 也未明确成功，优先排查 HID 授权链路")
            elif not any_true:
                log("WARN", "有输入 API 被调用但返回值非 True，建议检查参数形态与权限状态")
            else:
                log("INFO", "输入动作与画面变化均正常，控制链路大概率可用")

        except Exception:
            log("ERROR", f"验证失败：\n{traceback.format_exc()}")

        log("INFO", "=" * 56)
        log("INFO", "最小可操作性验证结束")
        log("INFO", "=" * 56)


if __name__ == "__main__":
    ip = get_local_ip()
    print("=" * 56)
    print("AIBote 最小可操作性验证脚本")
    print(f"本机 IP: {ip}")
    print(f"监听端口: {LISTEN_PORT}")
    print("手机端 AIBote App 连接后，点击“连接/开始脚本”")
    print("=" * 56)
    InputProbe.execute("0.0.0.0", LISTEN_PORT)
