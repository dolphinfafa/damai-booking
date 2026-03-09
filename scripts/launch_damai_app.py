# -*- coding: utf-8 -*-
"""
大麦 App 启动脚本
=================
功能：连接手机后，自动打开大麦 App 并验证是否启动成功。

使用方法：
  1. 确保 conda 虚拟环境 damai-booking 已激活：
       conda activate damai-booking
  2. 运行本脚本：
       python scripts/launch_damai_app.py
  3. 打开手机 AIBote 客户端 App，填入本机 IP（脚本启动时会打印），
     端口 16678，点击连接。
  4. 连接成功后，脚本将自动打开手机上的大麦 App。

前提条件：
  - 手机已安装大麦 App（包名：com.damai）
  - 手机已安装 AIBote 客户端 App，并开启无障碍权限
  - 手机与 PC 在同一 WiFi 局域网
"""

import os
import sys
import socket
import time
import datetime
import traceback

# ===========================================================================
# 依赖检查
# ===========================================================================
try:
    from PyAibote import AndroidBotMain
except ImportError:
    print("=" * 60)
    print("[错误] 未检测到 PyAibote 包，请先安装依赖：")
    print("  conda activate damai-booking")
    print("  pip install PyAibote -i https://pypi.tuna.tsinghua.edu.cn/simple")
    print("=" * 60)
    sys.exit(1)

# ===========================================================================
# 配置
# ===========================================================================
LISTEN_PORT = 16678
DAMAI_PACKAGE = "com.damai"          # 大麦 App 包名
WAIT_APP_LAUNCH_SECS = 5             # 等待 App 启动的秒数
SCREENSHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "screenshots"
)


# ===========================================================================
# 工具函数
# ===========================================================================

def log(level: str, msg: str):
    """统一日志格式：[LEVEL] HH:MM:SS 消息"""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{level}] {ts} {msg}", flush=True)   # flush=True 确保立即输出


def get_local_ip() -> str:
    """获取本机局域网 IP"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "无法自动获取，请手动查看 ipconfig"


def ensure_screenshots_dir():
    """确保截图目录存在"""
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


# ===========================================================================
# 主逻辑
# ===========================================================================

class DamaiLauncher(AndroidBotMain):
    """
    AIBote 控制类：连接手机后，自动打开大麦 App 并截图验证。
    每步骤独立 try/except，单步失败不影响后续步骤（鲁棒性原则）。
    """

    def script_main(self):
        # 最外层异常捕获：确保任何未预期的错误都能被打印出来
        try:
            self._run()
        except Exception:
            log("ERROR", f"script_main 发生未捕获异常：\n{traceback.format_exc()}")

    def _run(self):
        log("INFO", "=" * 50)
        log("INFO", "手机已连接！准备启动大麦 App...")
        log("INFO", "=" * 50)

        # ------------------------------------------------------------------ #
        # 步骤 1：获取设备基础信息（单独 try/except，容忍失败）
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 1/4] 获取设备基础信息...")
        try:
            # get_window_size 内部用 split('|') 解析，若返回空则会抛异常
            # 所以单独捕获，不让它阻断后续步骤
            window_size = self.get_window_size()
            log("INFO", f"  ✅ 屏幕分辨率：{window_size}")
        except Exception:
            log("WARN", f"  ⚠️  获取屏幕尺寸失败（不影响后续）：{traceback.format_exc(limit=2)}")

        try:
            package = self.get_package()
            log("INFO", f"  ✅ 当前前台应用：{package!r}")
        except Exception:
            log("WARN", f"  ⚠️  获取包名失败（不影响后续）：{traceback.format_exc(limit=2)}")

        # ------------------------------------------------------------------ #
        # 步骤 2：启动大麦 App
        # ------------------------------------------------------------------ #
        log("INFO", f"[步骤 2/4] 调用 start_app('{DAMAI_PACKAGE}')...")
        launched = False
        try:
            # start_app 内置重试机制（wait_time=5s）
            result = self.start_app(DAMAI_PACKAGE)
            if result:
                log("INFO", "  ✅ start_app 成功，大麦 App 已启动！")
                launched = True
            else:
                log("WARN", "  ⚠️  start_app 返回 False（超时重试后仍失败）")
                log("WARN", "      请确认：① 大麦 App 已安装 ② 无障碍权限已开启")
        except Exception:
            log("ERROR", f"  ❌ start_app 抛出异常：\n{traceback.format_exc()}")

        # ------------------------------------------------------------------ #
        # 步骤 3：等待页面加载
        # ------------------------------------------------------------------ #
        log("INFO", f"[步骤 3/4] 等待大麦 App 加载（{WAIT_APP_LAUNCH_SECS} 秒）...")
        time.sleep(WAIT_APP_LAUNCH_SECS)

        # ------------------------------------------------------------------ #
        # 步骤 4：截图验证
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 4/4] 截图验证启动结果...")
        try:
            ensure_screenshots_dir()
            ts_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            img_filename = f"damai_launch_{ts_str}.png"

            android_path = self.save_screenshot(img_filename)
            if android_path:
                log("INFO", f"  ✅ 手机截图路径：{android_path}")
                local_path = os.path.join(SCREENSHOTS_DIR, img_filename)
                pull_ok = self.pull_file(android_path, local_path)
                if pull_ok:
                    log("INFO", f"  ✅ 截图已保存到 PC：{local_path}")
                else:
                    log("WARN", "  ⚠️  截图拉取到 PC 失败，请检查手机存储权限")
            else:
                log("WARN", "  ⚠️  save_screenshot 返回 None")
        except Exception:
            log("ERROR", f"  ❌ 截图步骤异常：\n{traceback.format_exc()}")

        # 额外验证：确认大麦是否在前台
        try:
            current_pkg = self.get_package()
            if current_pkg and DAMAI_PACKAGE in current_pkg:
                log("INFO", f"  ✅ 验证通过：大麦 App 正在前台（{current_pkg}）")
            else:
                log("WARN", f"  ⚠️  当前前台为 {current_pkg!r}，大麦可能未完全启动")
        except Exception:
            log("WARN", f"  ⚠️  验证前台失败：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 完成
        # ------------------------------------------------------------------ #
        log("INFO", "=" * 50)
        log("INFO", "🎉 脚本执行完毕！" if launched else "❌ 大麦 App 启动失败，请查看上方错误信息。")
        log("INFO", "=" * 50)


# ===========================================================================
# 入口
# ===========================================================================

if __name__ == "__main__":
    local_ip = get_local_ip()
    print()
    print("=" * 60)
    print("  大麦网抢票软件 — 启动大麦 App")
    print("=" * 60)
    print(f"  本机 IP（请填入手机 AIBote App）：{local_ip}")
    print(f"  监听端口：{LISTEN_PORT}")
    print()
    print("  手机操作步骤：")
    print(f"    1. 打开手机上的 AIBote 客户端 App")
    print(f"    2. 服务器地址填：{local_ip}")
    print(f"    3. 端口填：{LISTEN_PORT}")
    print('    4. 点击"连接"')
    print("  连接成功后，大麦 App 将自动打开。")
    print("=" * 60)
    print()
    log("INFO", f"AIBote 服务已启动，监听端口 {LISTEN_PORT}，等待手机连接...")
    print("  （按 Ctrl+C 退出）")
    print("", flush=True)

    DamaiLauncher.execute("0.0.0.0", LISTEN_PORT)
