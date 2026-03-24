from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"
LOGS_DIR = ROOT_DIR / "logs"


@dataclass(frozen=True)
class AppSettings:
    android_serial: str | None = None
    adb_path: str | None = r"F:\platform-tools\adb.exe"
    damai_package: str = "cn.damai"
    settings_package: str = "com.android.settings"
    screenshot_dir: Path = SCREENSHOTS_DIR
    log_dir: Path = LOGS_DIR
    operation_delay_seconds: float = 1.0
