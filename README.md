# damai-booking

Android automation project for Damai, now refactored to use `uiautomator2` as the primary device control framework.

## Current status

This repository is now on a practical migration path:

- `AIBote` scripts are kept under `scripts/` as historical diagnostics.
- New device control is implemented through `uiautomator2`.
- A minimal `src/` structure is in place so we can keep growing the project without rewriting from scratch again.

## Stack

- Python 3.10+
- `uiautomator2`
- `adbutils`
- `Pillow`
- `requests`
- `pytest`

## Quick start

1. Create and activate the environment:

```bash
conda create -n damai-booking python=3.10.0 -y
conda activate damai-booking
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

2. Prepare the Android phone:

```bash
adb devices
python -m uiautomator2 init
```

3. Run the minimal probe:

```bash
python scripts/test_u2_connection.py
```

4. Launch Damai with the new driver:

```bash
python scripts/launch_damai_u2.py
```

## Project layout

```text
damai-booking/
├── main.py
├── scripts/
│   ├── test_u2_connection.py
│   ├── launch_damai_u2.py
│   ├── test_aibote_connection.py
│   ├── test_input_control_minimal.py
│   └── test_hid_control.py
├── src/
│   ├── booking/
│   │   └── page_actions.py
│   ├── config/
│   │   └── settings.py
│   ├── device/
│   │   └── u2_driver.py
│   └── utils/
│       └── logger.py
└── milestone/
```

## Notes

- The new primary driver is `src/device/u2_driver.py`.
- `scripts/test_u2_connection.py` is the first script to run when verifying a new device.
- Old AIBote scripts are intentionally preserved for comparison and rollback analysis during the migration.
