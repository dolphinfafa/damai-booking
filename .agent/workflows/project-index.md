# 大麦网抢票软件 — Project Index（Agent 阅读专用）

> 编码：UTF-8 | 最后更新：2026-03-08（M1 进行中）
> **Agent 每次执行任务前必须先阅读本文档**

---

## 1. 项目简介

本项目是一款运行在 Windows PC 端的自动化抢票工具，通过 **AIBote 框架**远程控制 Android 手机上的大麦 App，实现全流程无人值守抢票。当前处于 **M1 基础框架阶段**，已完成 conda 环境搭建、PyAibote SDK 安装及连接测试脚本。

| 属性 | 值 |
|------|-----|
| 项目名称 | damai-booking |
| 工作目录 | `f:\workspace\damai-booking` |
| 语言 | Python 3.10.0 |
| 运行环境 | conda 虚拟环境 `damai-booking` |
| 激活命令 | `conda activate damai-booking` |
| 目标平台 | Windows 10/11（PC 控制端）+ Android 8.0+（手机端） |

---

## 2. 目录结构规划

```
damai-booking/
├── .agent/
│   └── workflows/               # Agent 工作流文档
│       ├── project-index.md     # 本文件（Agent 专用索引）
│       └── project-overview.md  # 用户可读的项目总览
├── scripts/                     # ✅ 已创建
│   └── test_aibote_connection.py  # AIBote 连接测试脚本（M1）
├── src/                         # 🔄 规划中，随里程碑逐步创建
│   ├── core/                    # 核心抢票逻辑
│   │   ├── __init__.py
│   │   ├── ticket_bot.py        # 主抢票入口，协调各模块
│   │   ├── scheduler.py         # 定时任务调度（NTP 对时）
│   │   └── ntp_sync.py          # NTP 时间同步工具
│   ├── device/                  # 设备管理
│   │   ├── __init__.py
│   │   ├── device_manager.py    # 设备发现、连接、心跳检测
│   │   └── aibote_driver.py     # AIBote Android Driver 封装
│   ├── booking/                 # 抢票流程
│   │   ├── __init__.py
│   │   ├── flow_controller.py   # 抢票流程状态机
│   │   ├── page_actions.py      # 页面操作原子函数（点击/滑动/输入）
│   │   └── captcha_handler.py   # 验证码处理（OCR / 人工介入）
│   ├── config/                  # 配置管理
│   │   ├── __init__.py
│   │   ├── config_manager.py    # 读写配置文件
│   │   ├── models.py            # 数据模型（演出、账号、设备等）
│   │   └── crypto.py            # AES-256 加密（保护身份证信息）
│   ├── notification/            # 通知推送
│   │   ├── __init__.py
│   │   ├── notifier.py          # 通知统一接口
│   │   ├── windows_toast.py     # Windows 桌面通知
│   │   └── webhook.py           # 企业微信 / Bark 推送
│   ├── ui/                      # PC 端图形界面（PyQt6）
│   │   ├── __init__.py
│   │   ├── main_window.py       # 主窗口
│   │   ├── device_panel.py      # 设备列表面板
│   │   ├── task_panel.py        # 演出任务面板
│   │   └── log_panel.py         # 实时日志面板
│   └── utils/                   # 公共工具
│       ├── __init__.py
│       ├── logger.py            # 日志配置（按日归档）
│       └── screenshot.py        # 截图工具（时间戳命名）
├── data/
│   ├── tasks.json               # 抢票任务配置（明文，不含敏感信息）
│   ├── attendees.enc            # 观演人信息（AES-256 加密存储）
│   └── devices.json             # 设备绑定配置
├── logs/                        # 运行日志（按日期归档）
├── screenshots/                 # 关键操作截图存档
├── tests/                       # 单元测试
│   ├── test_config.py
│   ├── test_device.py
│   └── test_booking_flow.py
├── PRD.md                       # 产品需求文档
├── requirements.txt             # Python 依赖包
├── main.py                      # 程序入口（启动 UI 或 CLI）
└── README.md                    # 项目说明
```

---

## 3. 功能模块索引

| 模块编号 | 模块名称 | 源码位置 | PRD 章节 | 开发里程碑 |
|---------|---------|---------|---------|-----------|
| F1 | 设备管理 | `src/device/` | F1 | M1 |
| F2 | 账号与观演人管理 | `src/config/` | F2 | M1 |
| F3 | 演出配置 | `src/config/models.py` | F3 | M1 |
| F4 | 抢票执行 | `src/booking/`, `src/core/` | F4 | M2, M4 |
| F5 | 日志与监控 | `src/utils/logger.py`, `src/utils/screenshot.py` | F5 | M2 |
| F5.3 | 通知推送 | `src/notification/` | F5-3 | M5 |
| F6 | 系统设置 | `src/config/config_manager.py` | F6 | M3 |
| UI | PC 端界面 | `src/ui/` | 五 | M3 |

---

## 4. 数据模型速查

### 4.1 抢票任务（Task）

```python
# src/config/models.py
@dataclass
class TicketTask:
    task_id: str              # UUID
    name: str                 # 演出名称（用于日志标识）
    show_id: str              # 大麦 App 演出 ID 或链接
    open_time: datetime       # 开抢时间（本地时区 Asia/Shanghai）
    target_tiers: list[str]   # 目标票档（优先级从高到低）
    ticket_count: int         # 购票数量（1~4）
    attendee_ids: list[str]   # 关联的观演人 ID 列表
    device_ids: list[str]     # 指定执行设备（空=全部可用设备）
    status: str               # pending | running | success | failed
```

### 4.2 观演人（Attendee）

```python
@dataclass
class Attendee:
    attendee_id: str          # UUID
    name: str                 # 姓名
    id_card: str              # 身份证号（加密存储）
```

### 4.3 设备（Device）

```python
@dataclass
class Device:
    device_id: str            # ADB 设备序列号
    name: str                 # 用户自定义名称（如 "红米K60"）
    bound_account: str        # 绑定的大麦账号手机号（仅标识，不存密码）
    status: str               # connected | disconnected | busy
```

### 4.4 系统配置（AppConfig）

```python
@dataclass
class AppConfig:
    ntp_server: str           # 默认 "ntp.aliyun.com"
    warmup_seconds: int       # 预热提前秒数，默认 60
    max_retries: int          # 最大重试次数，默认 5
    action_delay_min: int     # 随机延迟下限 ms，默认 100
    action_delay_max: int     # 随机延迟上限 ms，默认 300
    screenshot_dir: str       # 默认 "./screenshots/"
    log_dir: str              # 默认 "./logs/"
```

---

## 5. 核心流程状态机

抢票流程（`src/booking/flow_controller.py`）使用状态机管理，状态转移如下：

```
IDLE
 │
 ▼ (任务启动)
WARMING_UP         ← 开抢前 60s，App 预热、导航至演出页
 │
 ▼ (时间到达)
CLICKING_BUY       ← 点击"立即购买"
 │
 ▼ (成功进入购票页)
SELECTING_TIER     ← 选票档
 │
 ▼
SELECTING_COUNT    ← 选数量
 │
 ▼
CONFIRMING_ORDER   ← 选观演人、核对订单、提交
 │
 ▼
PAYING             ← 支付页面
 │
 ├──▶ SUCCESS      ← 支付成功
 │
 └──▶ FAILED       ← 任意步骤失败/超时/验证码
          │
          └──▶ RETRY（最多 5 次）→ CLICKING_BUY
```

---

## 6. 关键技术约定

### 6.1 Python 运行环境

- **必须使用 conda 虚拟环境**：`damai-booking`（Python 3.10.0）
- 所有脚本执行前确认环境已激活：`conda activate damai-booking`
- 安装依赖：`pip install -r requirements.txt`
- **禁止在 base 环境下运行任何项目代码**

### 6.2 AIBote 框架接入规范

- AIBote Android Driver 统一通过 `src/device/aibote_driver.py` 封装调用，其他模块不直接导入 AIBote SDK
- 元素定位优先使用**文本定位**（`find_element_by_text`），其次使用**相对 XPath**；避免使用绝对坐标，以应对不同分辨率手机
- 每个页面操作后必须有**随机延迟**（使用 `utils/logger.py` 中封装的 `random_sleep()` 函数）

### 6.3 鲁棒性原则（★ 重要）

Agent 在实现任何功能时，**必须遵守以下原则，确保修改 A 功能不导致 B 功能受损**：

1. **模块独立性**：各模块（device/booking/config/ui/notification）之间通过接口通信，不直接引用内部实现
2. **配置只读原则**：任何模块只能通过 `config_manager.py` 读写配置，禁止在业务逻辑中直接操作 JSON 文件
3. **异常隔离**：每个设备的抢票任务运行在独立线程中，单设备异常不得影响其他设备任务
4. **原子化操作**：`page_actions.py` 中每个操作函数只做"一件事"，不包含流程判断逻辑（流程判断在 `flow_controller.py`）
5. **向后兼容**：任何对数据模型（`models.py`）的修改，必须保持对旧版 `tasks.json` / `devices.json` 配置文件的兼容性（新增字段提供默认值）
6. **测试覆盖**：每个模块的新功能必须在 `tests/` 目录下有对应的单元测试，修改前先运行已有测试确认通过

### 6.4 日志规范

- 使用 `src/utils/logger.py` 中的 `get_logger(module_name)` 获取 logger
- 日志格式：`[LEVEL] YYYY-MM-DD HH:MM:SS [设备ID/模块名] 消息内容`
- 关键节点（点击购买、提交订单、支付结果）同时触发截图

---

## 7. 里程碑与进度追踪

| ID | 里程碑 | 核心文件 | 状态 |
|----|--------|---------|------|
| M1 | 基础框架（环境搭建、连接测试） | `scripts/test_aibote_connection.py`, `requirements.txt` | 🔄 进行中 |
| M2 | 核心抢票流程（单设备全链路） | `src/booking/`, `src/core/` | ⬜ 未开始 |
| M3 | PC 端配置 UI | `src/ui/` | ⬜ 未开始 |
| M4 | 稳定性增强（重试/崩溃恢复/NTP） | `src/core/scheduler.py`, `src/core/ntp_sync.py` | ⬜ 未开始 |
| M5 | 多设备并发 + 消息推送 | `src/notification/` | ⬜ 未开始 |
| M6 | 测试与打包发布 | `tests/`, PyInstaller | ⬜ 未开始 |

---

## 8. 文档索引

| 文档 | 路径 | 用途 |
|------|------|------|
| PRD | `PRD.md` | 完整产品需求文档 |
| 项目索引（本文） | `.agent/workflows/project-index.md` | Agent 任务执行参考 |
| 项目总览 | `.agent/workflows/project-overview.md` | 用户可读的架构总览 |
