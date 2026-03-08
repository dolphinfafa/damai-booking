# 大麦网自动抢票软件

> 通过 **AIBote 框架** 在 PC 端控制 Android 手机中的大麦 App，实现全流程自动化抢票。

---

## 📋 功能概述

- 🚀 **精准触发**：与 NTP 时间服务器同步，开抢瞬间自动点击
- 📱 **免 Root**：基于 AIBote 无障碍驱动，无需 Root 手机
- 🔄 **自动重试**：失败自动切换备用票档，最多重试 5 次
- 📲 **多设备并发**：一台 PC 可同时控制最多 4 台手机（多账号同时抢）
- 🔔 **完成通知**：抢票成功/失败后推送桌面通知或微信通知

---

## 🛠️ 技术架构

```
手机（AIBote 客户端 App）
    │  主动发起 TCP 连接
    ▼
PC（本项目 Python 脚本）
    │  发送控制指令
    ▼
大麦 App 被自动化操作
```

**核心依赖**：[AIBote 框架](https://www.aibote.net) · Python 3.10 · PyAibote SDK

---

## ⚡ 快速开始

### 1. 环境准备

```bash
# 创建 conda 虚拟环境（Python 3.10.0）
conda create -n damai-booking python=3.10.0 -y
conda activate damai-booking

# 安装 Python 依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 手机配置

1. 在手机上安装 **AIBote 客户端 App**（[官网下载](https://www.aibote.net)）
2. 给 AIBote App 开启 **无障碍权限**（设置 → 无障碍 → AIBote）
3. 确保手机与电脑在**同一 WiFi 局域网**下（或使用 USB 连接）

### 3. 连接测试

```bash
conda activate damai-booking
python scripts/test_aibote_connection.py
```

脚本会打印本机 IP 和端口，在手机 AIBote App 中填入后点击连接，屏幕会逐步打印测试结果，并在 `screenshots/` 目录下保存截图。

---

## 📁 目录结构

```
damai-booking/
├── scripts/
│   └── test_aibote_connection.py   # AIBote 连接测试脚本（M1）
├── src/                            # 核心业务代码（开发中）
│   ├── core/                       # 抢票调度入口
│   ├── device/                     # 设备管理与 AIBote 封装
│   ├── booking/                    # 抢票流程状态机
│   ├── config/                     # 配置管理与数据模型
│   ├── notification/               # 消息推送
│   ├── ui/                         # PyQt6 图形界面
│   └── utils/                      # 公共工具（日志、截图）
├── data/                           # 配置数据（不含敏感信息）
├── logs/                           # 运行日志（按日归档）
├── screenshots/                    # 关键操作截图存档
├── tests/                          # 单元测试
├── PRD.md                          # 产品需求文档
└── requirements.txt                # Python 依赖
```

---

## 📅 开发进度

| 里程碑 | 内容 | 状态 |
|--------|------|------|
| M1 基础框架 | AIBote 环境搭建、连接测试 | 🔄 进行中 |
| M2 核心抢票流程 | 单设备完整购票链路 | ⬜ 未开始 |
| M3 PC 端 UI | PyQt6 图形配置界面 | ⬜ 未开始 |
| M4 稳定性增强 | 重试/崩溃恢复/NTP 同步 | ⬜ 未开始 |
| M5 多设备并发 | 并发抢票 + 消息推送 | ⬜ 未开始 |
| M6 测试与发布 | 打包为 .exe | ⬜ 未开始 |

---

## ⚠️ 免责声明

本项目仅供学习自动化技术使用，请遵守大麦网用户协议及相关法律法规。使用本工具产生的一切后果由使用者自行承担。

---

## 📄 文档

- [产品需求文档 PRD.md](PRD.md)
- [AIBote 官方文档](https://www.aibote.net/technology.html)
