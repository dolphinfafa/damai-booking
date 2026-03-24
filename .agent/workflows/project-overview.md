# damai-booking - Project Overview

> Encoding: UTF-8
> Last updated: 2026-03-24
> Version: v0.3

## Architecture

The project now uses a simpler and more maintainable structure centered on `uiautomator2`.

```text
Windows PC
  ├─ Python project
  │  ├─ src/device/u2_driver.py
  │  ├─ src/booking/page_actions.py
  │  ├─ src/config/settings.py
  │  └─ src/utils/logger.py
  └─ ADB + uiautomator2 client

Android phone
  ├─ USB debugging / ADB connection
  ├─ uiautomator2 service
  └─ Damai app
```

## What changed

The original plan and documents were written around AIBote. That is no longer the active implementation direction.

Current practical direction:

- `uiautomator2` is the main framework.
- `AIBote` scripts remain in the repo only as debugging history.
- New development should go into `src/` and new scripts should use the `U2Driver`.

## Current files that matter most

- `src/device/u2_driver.py`: main device driver wrapper
- `src/booking/page_actions.py`: shared page actions
- `scripts/test_u2_connection.py`: minimal connection and hierarchy probe
- `scripts/launch_damai_u2.py`: launch Damai and capture a screenshot
- `main.py`: minimal project entry point

## Verified progress

As of 2026-03-24:

- Host environment migrated to `uiautomator2` dependencies.
- `uiautomator2 init` is resolved.
- `uiautomator2 doctor` is healthy.
- `scripts/test_u2_connection.py` runs successfully.

This means the project has passed the basic migration checkpoint:

- device connection works
- automation service works
- Python-side project structure works

## Risks

- Damai may expose only part of its UI tree depending on the page type.
- Some pages may still require coordinate tapping, fallback selectors, or screenshot-based verification.
- Text input may still need separate verification even if app start, click, and screenshot work.

## Next milestone focus

The next useful milestone is no longer “make AIBote controllable”. It is:

1. inspect the Damai page structure with `uiautomator2`
2. identify stable selectors for launch / buy / tier selection
3. move probe scripts into reusable booking flow modules
