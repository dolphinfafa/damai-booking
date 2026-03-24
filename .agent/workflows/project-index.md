# damai-booking - Project Index

> Encoding: UTF-8
> Last updated: 2026-03-25
> Current status: `uiautomator2` migration complete at the environment level; Damai event-detail automation in progress

## 1. Project summary

This project is a Windows-hosted Android automation tool for Damai.

The old AIBote route is no longer the main development direction. The active stack is now:

- `uiautomator2` for page hierarchy reading
- direct `adb shell input` fallback for tap / swipe / keyevent
- lightweight Python modules under `src/`

Current practical goal:

- let the user or script reach the correct Damai event page
- automate the purchase entry and later booking steps from that page

## 2. Workspace layout

```text
damai-booking/
├── .agent/
│   └── workflows/
│       ├── project-index.md
│       └── project-overview.md
├── milestone/
│   ├── 2026-03-10.md
│   ├── 2026-03-24.md
│   └── 2026-03-25.md
├── screenshots/
├── scripts/
│   ├── launch_damai_u2.py
│   ├── probe_damai_page.py
│   ├── search_event_by_name.py
│   ├── test_aibote_connection.py
│   ├── test_direct_adb_input.py
│   ├── test_hid_control.py
│   ├── test_home_purchase_entry.py
│   ├── test_input_control_minimal.py
│   └── test_u2_connection.py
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
| Device driver | `src/device/u2_driver.py` | active | Main Android driver wrapper around `uiautomator2`, plus direct ADB input fallback |
| Settings | `src/config/settings.py` | active | Central package names, directories, and host `adb.exe` path |
| Page actions | `src/booking/page_actions.py` | active | Shared actions and future reusable booking flow code |
| Connection probe | `scripts/test_u2_connection.py` | active | Verifies connection, screenshot, hierarchy |
| Damai launch probe | `scripts/launch_damai_u2.py` | active | Launches Damai and captures state |
| Damai page probe | `scripts/probe_damai_page.py` | active | Dumps current texts, clickables, and Damai-specific keyword matches |
| Event search flow | `scripts/search_event_by_name.py` | active | Opens Damai, enters search, searches event, attempts to open matched result |
| Direct ADB input probe | `scripts/test_direct_adb_input.py` | active | Validates whether `adb shell input` really changes the phone screen |
| Home purchase probe | `scripts/test_home_purchase_entry.py` | experimental | Tests home-page purchase entry clicking |
| AIBote scripts | `scripts/test_aibote_connection.py`, `scripts/test_input_control_minimal.py`, `scripts/test_hid_control.py` | legacy | Historical diagnostics only |

## 4. Environment assumptions

- OS: Windows 10/11
- Python: 3.10
- Package manager: conda environment `damai-booking`
- Android connectivity: ADB over USB
- Host `adb.exe`: currently configured as `F:\platform-tools\adb.exe`
- Android automation framework: `uiautomator2`

## 5. Current verified state

Verified as of 2026-03-25:

- `uiautomator2 init` and `uiautomator2 doctor` are healthy
- project import path issues are fixed
- Damai can be launched and inspected from Python
- page hierarchy and visible text extraction work on Damai pages
- direct `adb shell input tap/swipe` initially failed due to phone-side restrictions, then succeeded after changing phone settings
- `scripts/test_direct_adb_input.py` now proves real input success with screenshot hash changes
- `scripts/search_event_by_name.py` can now:
  - enter Damai home
  - open the search entry
  - input the target keyword
  - reach the Damai search results page

## 6. Current blocker

The remaining blocker is no longer host/device control. It is result-page matching and navigation strategy:

- the script can reach Damai search results
- but matching the exact event card versus search box / recommendation / grab feed still needs refinement
- user feedback suggests a faster workflow may be:
  - user manually opens the target event detail page
  - automation starts from the detail page and handles only purchase-related actions

## 7. Immediate next steps

1. Add a dedicated event-detail probe script for the user-assisted flow.
2. Capture stable selectors for `预约抢票` / `立即购买` / `去预约` / city selection on the target event page.
3. Convert search flow into an optional helper path rather than a required first step.
4. Keep `adb` fallback enabled in the driver because the phone requires that lower-level path for reliable control.
