# -*- coding: utf-8 -*-
"""
AIBote 连接测试脚本
==================
功能：验证 PC 端能否通过 AIBote 框架连接并控制 Android 手机，打开大麦 App。

使用方法：
  1. 确保 conda 虚拟环境 damai-booking 已激活：
       conda activate damai-booking
  2. 运行本脚本：
       python scripts/test_aibote_connection.py
  3. 打开手机上的 AIBote 客户端 App，填入本机 IP（见脚本启动时打印），端口 16678，点击连接。
  4. 观察控制台输出及 screenshots/ 目录下生成的截图。

架构说明：
  - 手机 AIBote 客户端 App 主动发起 TCP 连接到本机
  - 本脚本启动 TCP 服务器（通过 PyAibote SDK），等待手机连接
  - 连接成功后，下发指令控制手机
"""

import os
import sys
import socket
import time
import datetime
import traceback

# ===========================================================================
# 鲁棒性原则：先验证依赖可用，避免运行时 ImportError 导致难以排查的错误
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
LISTEN_PORT = 16678                          # AIBote 默认监听端口
DAMAI_PACKAGE = "com.damai"                  # 大麦 App 包名
SCREENSHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "screenshots"
)
ANDROID_SCREENSHOT_PATH = (
    "/storage/emulated/0/Android/data/com.aibot.client/files/test_shot.png"
)


# ===========================================================================
# 工具函数
# ===========================================================================

def log(level: str, msg: str):
    """统一日志格式：[LEVEL] HH:MM:SS 消息"""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{level}] {ts} {msg}")


def get_local_ip() -> str:
    """获取本机局域网 IP，供用户填入手机 AIBote App"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "无法自动获取，请手动查看 ipconfig"


def ensure_screenshots_dir():
    """确保截图目录存在（鲁棒性：不依赖外部工具）"""
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


# ===========================================================================
# 测试主逻辑（继承 AndroidBotMain，实现 script 方法）
# ===========================================================================

class DamaiConnectionTest(AndroidBotMain):
    """
    AIBote 测试类，每当有新手机连接时，SDK 会自动在新线程调用 script()。
    鲁棒性：每个测试步骤独立 try/except，单步失败不影响后续步骤。
    """

    def script_main(self):
        log("INFO", "=" * 50)
        log("INFO", "手机已连接！开始执行连接测试...")
        log("INFO", "=" * 50)

        # ------------------------------------------------------------------ #
        # 步骤 1：获取设备基础信息
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 1/6] 获取设备屏幕尺寸...")
        try:
            window_size = self.get_window_size()
            if window_size:
                log("INFO", f"  ✅ 屏幕尺寸：{window_size}")
            else:
                log("WARN", "  ⚠️  get_window_size 返回空，但连接正常")
        except Exception:
            log("ERROR", f"  ❌ 获取屏幕尺寸失败：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 步骤 2：获取当前前台应用包名
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 2/6] 获取当前前台包名...")
        try:
            package = self.get_package()
            log("INFO", f"  ✅ 当前包名：{package}")
        except Exception:
            log("ERROR", f"  ❌ 获取包名失败：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 步骤 3：启动大麦 App
        # ------------------------------------------------------------------ #
        log("INFO", f"[步骤 3/6] 启动大麦 App（包名：{DAMAI_PACKAGE}）...")
        try:
            result = self.start_app(DAMAI_PACKAGE)
            if result:
                log("INFO", "  ✅ start_app 指令发送成功")
            else:
                log("WARN", "  ⚠️  start_app 返回 False，请确认大麦 App 已安装在手机上")
        except Exception:
            log("ERROR", f"  ❌ 启动大麦 App 失败：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 步骤 4：等待页面加载
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 4/6] 等待大麦 App 加载（3 秒）...")
        time.sleep(3)

        # ------------------------------------------------------------------ #
        # 步骤 5：截图并拉取到 PC
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 5/6] 对当前屏幕截图...")
        try:
            # save_screenshot 只需传文件名，会自动保存在 /storage/emulated/0/ 下
            img_filename = "test_shot.png"
            shot_path = self.save_screenshot(img_filename)
            if shot_path:
                log("INFO", f"  ✅ 手机端截图完成，路径：{shot_path}")
                # 将手机截图拉取到 PC
                ensure_screenshots_dir()
                ts_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                local_path = os.path.join(SCREENSHOTS_DIR, f"test_{ts_str}.png")
                pull_ok = self.pull_file(shot_path, local_path)
                if pull_ok:
                    log("INFO", f"  ✅ 截图已保存到 PC：{local_path}")
                else:
                    log("WARN", "  ⚠️  截图拉取失败，请检查手机存储权限")
            else:
                log("WARN", "  ⚠️  save_screenshot 返回 None，截图失败")
        except Exception:
            log("ERROR", f"  ❌ 截图步骤异常：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 步骤 6：检查大麦 App 是否正在运行
        # ------------------------------------------------------------------ #
        log("INFO", "[步骤 6/6] 验证大麦 App 是否在前台运行...")
        try:
            is_running = self.app_is_running(DAMAI_PACKAGE)
            if is_running:
                log("INFO", "  ✅ 大麦 App 正在前台运行，连接测试全部通过！")
            else:
                log("WARN", "  ⚠️  大麦 App 未检测到在前台，可能尚未完全启动，请手动确认")
        except Exception:
            log("ERROR", f"  ❌ 检查 App 状态失败：{traceback.format_exc(limit=1)}")

        # ------------------------------------------------------------------ #
        # 测试完成
        # ------------------------------------------------------------------ #
        log("INFO", "=" * 50)
        log("INFO", "🎉 连接测试执行完毕！")
        log("INFO", "   请查看 screenshots/ 目录中的截图确认结果。")
        log("INFO", "=" * 50)


# ===========================================================================
# 入口
# ===========================================================================

if __name__ == "__main__":
    local_ip = get_local_ip()
    print()
    print("=" * 60)
    print("  大麦网抢票软件 — AIBote 连接测试")
    print("=" * 60)
    print(f"  本机 IP（请填入手机 AIBote App）：{local_ip}")
    print(f"  监听端口：{LISTEN_PORT}")
    print()
    print("  手机操作步骤：")
    print(f"    1. 打开手机 AIBote 客户端 App")
    print(f"    2. 服务器地址填：{local_ip}")
    print(f"    3. 端口填：{LISTEN_PORT}")
    print('    4. 点击"连接"')
    print("=" * 60)
    print()
    log("INFO", f"AIBote 服务已启动，监听端口 {LISTEN_PORT}，等待手机连接...")
    print("  （按 Ctrl+C 退出）")
    print()

    # execute() 是 AndroidBotMain 提供的类方法，负责启动 TCP 服务器
    # IP 填 "0.0.0.0" 表示监听所有网卡（手机通过局域网 IP 连入）
    DamaiConnectionTest.execute("0.0.0.0", LISTEN_PORT)
