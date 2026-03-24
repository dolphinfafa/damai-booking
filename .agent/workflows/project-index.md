# damai-booking - Project Index

> Encoding: UTF-8
> Last updated: 2026-03-24
> Current status: migration from AIBote to uiautomator2 in progress

## 1. Project summary

This project is a Windows-hosted Android automation tool for Damai. The original control path was based on AIBote, but the active migration path is now `uiautomator2`.

Current direction:

- Keep old AIBote scripts for diagnostics and historical reference.
- Use `uiautomator2` as the new primary Android automation framework.
- Grow the codebase from a lightweight `src/` skeleton instead of adding more one-off scripts.

## 2. Workspace layout

```text
damai-booking/
├── .agent/
│   └── workflows/
│       ├── project-index.md
│       └── project-overview.md
├── milestone/
│   ├── 2026-03-10.md
│   └── 2026-03-24.md
├── screenshots/
├── scripts/
│   ├── test_u2_connection.py
│   ├── launch_damai_u2.py
│   ├── test_aibote_connection.py
│   ├── test_input_control_minimal.py
│   └── test_hid_control.py
├── src/
│   ├── booking/
│   │   ├── __init__.py
│   │   └── page_actions.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── device/
│   │   ├── __init__.py
│   │   └── u2_driver.py
│   ├── utils/
│   │   ├── __init__.py
│   │   └── logger.py
│   └── __init__.py
├── main.py
├── PRD.md
├── README.md
└── requirements.txt
```

## 3. Active modules

| Area | File | Status | Notes |
|------|------|--------|-------|
| Device driver | `src/device/u2_driver.py` | active | Main Android driver wrapper around `uiautomator2` |
| Basic actions | `src/booking/page_actions.py` | active | Shared page actions for settings / Damai probes |
| Settings | `src/config/settings.py` | active | Central app package names and path settings |
| Logging | `src/utils/logger.py` | active | Basic console/file logger |
| Connection probe | `scripts/test_u2_connection.py` | active | First script to validate a device with uiautomator2 |
| Damai launch probe | `scripts/launch_damai_u2.py` | active | Launches Damai and saves a screenshot |
| AIBote diagnostics | `scripts/test_aibote_connection.py` | legacy | Historical reference only |
| AIBote input diagnostics | `scripts/test_input_control_minimal.py` | legacy | Historical reference only |
| AIBote HID diagnostics | `scripts/test_hid_control.py` | legacy | Historical reference only |

## 4. Environment assumptions

- OS: Windows 10/11
- Python: 3.10
- Package manager: conda environment `damai-booking`
- Android connectivity: ADB available on the host machine
- Android automation framework: `uiautomator2`

## 5. Current verified state

Verified as of 2026-03-24:

- `uiautomator2 init` issue was resolved on the phone side.
- `uiautomator2 doctor` starts the service successfully.
- `scripts/test_u2_connection.py` now runs successfully after fixing Python import path handling.

Implication:

- The new framework bootstrap is working.
- We can now move from environment setup to Damai-specific page inspection and action logic.

## 6. Immediate next steps

1. Run `scripts/launch_damai_u2.py` and verify the active package and screenshot output.
2. Add a Damai page probe that dumps visible text and clickable controls from the current page.
3. Start migrating action logic from old diagnostic scripts into the new `src/` structure.
4. Decide whether to keep old AIBote scripts long-term or archive them after the uiautomator2 path is stable.
