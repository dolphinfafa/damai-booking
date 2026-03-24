# damai-booking - Project Overview

> Encoding: UTF-8
> Last updated: 2026-03-25
> Version: v0.4

## Architecture

The project now uses a hybrid control model:

```text
Windows PC
  ├── Python project
  │   ├── src/device/u2_driver.py
  │   ├── src/config/settings.py
  │   ├── src/booking/page_actions.py
  │   └── scripts/*.py
  ├── uiautomator2 client
  └── adb.exe (currently F:\platform-tools\adb.exe)

Android phone
  ├── USB debugging / ADB connection
  ├── uiautomator2 service
  ├── Damai app
  └── phone-side settings that allow adb input injection
```

Control model in practice:

- use `uiautomator2` to read hierarchy, texts, package/activity, and screenshots
- use direct `adb shell input` as the reliable fallback for tap / swipe / keyevent

## What changed

Compared with the previous AIBote-oriented plan:

- AIBote is no longer the active implementation path
- `uiautomator2` is the main framework
- the driver now contains explicit ADB fallback logic
- the repo gained multiple focused probe scripts instead of only connection checks

## Current files that matter most

- `src/device/u2_driver.py`
  - central device wrapper
  - direct ADB fallback
  - hierarchy parsing helpers
  - click-target lookup helpers
- `src/config/settings.py`
  - package names
  - screenshot/log directories
  - configured `adb_path`
- `scripts/test_direct_adb_input.py`
  - proves whether host-side ADB input is actually changing the phone screen
- `scripts/probe_damai_page.py`
  - inspects current Damai page, popups, clickable elements, and keyword matches
- `scripts/search_event_by_name.py`
  - automates the search flow and current result-matching experiments

## Verified progress

As of 2026-03-25:

- `uiautomator2` environment setup is complete
- Damai home page can be opened and inspected
- search entry can be opened from Damai home
- target keyword can be input into the search field
- after phone-side settings were changed, direct ADB tap/swipe now succeeds
- screenshot hashes prove that host-side input is now real, not only logical success

This moves the project from framework migration into page-level workflow tuning.

## Known risks

- Damai search results can contain:
  - the search input itself
  - tour summary cards
  - city sub-cards
  - recommendation or grab-feed entries
- naive text matching can open the wrong page
- the user observed that auto-search is slower than desired
- for real booking, a semi-manual flow may be both faster and more robust

## Recommended near-term flow

Preferred near-term flow:

1. user manually opens the exact target event page
2. script starts from that page
3. script identifies the purchase entry (`预约抢票`, `立即购买`, `去预约`, etc.)
4. script handles the purchase path from there

This avoids spending more time on search-page disambiguation before purchase-page automation is stable.

## Next milestone focus

The next milestone is:

1. build a dedicated event-detail probe
2. capture stable selectors on the target event detail page
3. automate purchase-entry click from the detail page
4. then move on to city selection, ticket tier, quantity, and audience selection
