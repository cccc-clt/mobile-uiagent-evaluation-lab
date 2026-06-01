---
title: Mobile UIAgent Evaluation Lab
emoji: 📱
colorFrom: orange
colorTo: indigo
sdk: streamlit
app_file: app.py
pinned: false
---

# Mobile UIAgent Evaluation Lab

**手机智能操控 Agent 评测平台**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?logo=streamlit)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 一句话介绍

**Mobile UIAgent Evaluation Lab** 是一个面向手机智能操控 Agent 的**任务评测与产品分析平台**：模拟 AI Agent 在移动端场景中的任务执行过程，并从任务完成率、意图理解、步骤准确率、完成耗时、错误类型、跨 App 执行能力与安全风险等维度进行**产品化评估**，支撑评测集设计、效果验收与竞品洞察。

---

## 为什么做这个项目

AI Agent 正在从「聊天问答」走向**真实任务执行**。手机是用户最高频的任务入口——点外卖、查信息、调系统、跨 App 办事，都发生在掌上的多个应用之间。

**UIAgent（手机智能操控 Agent）** 需要在这些场景里完成：

- **跨 App** 跳转与上下文传递  
- **多步骤** 规划与执行（搜索 → 选择 → 确认 → 支付）  
- **强上下文** 记忆（用户意图、中间状态、失败恢复）  
- **安全边界** 把控（发送、支付、权限、删除）

没有统一的**评测体系、任务 Case 库与指标规范**，产品团队很难回答：

- 这个版本比上一版好在哪里？  
- 失败 Case 该优先修意图理解还是 UI 定位？  
- 和竞品相比，移动端适配差距有多大？

本项目用**可运行的产品 Demo** 给出一种答案：把「评什么、怎么评、如何验收、如何复盘」做成一套可演示、可扩展的方法论与工具链，而不是一次性脚本或课程作业。

---

## 对应小米 JD 的能力

> 面向 **小米 AI 产品实习生 · UIAgent / 手机智能操控** 方向

| JD 能力方向 | 在本项目中的体现 |
|-------------|------------------|
| **竞品调研** | 5 款主流 Agent 能力矩阵、雷达图、行业趋势摘要、优势/短板/对小米 UIAgent 启发 |
| **评测体系建设** | 8 项产品化指标定义（公式、场景、验收口径）+ 8 类错误 Taxonomy |
| **Case 分析** | 多维筛选评测记录、趋势跟踪、自动分析总结与失败归因 |
| **产品需求梳理** | Case 含用户意图与成功标准；指标与任务分类映射；优化建议可写入 PRD |
| **数据指标设计** | Task Completion Rate、Cross-App Success Rate、Safety Risk Rate 等可跟踪指标 |
| **AI Coding 项目经验** | 借助 Cursor / Claude 等工具完成架构、数据、页面与规则引擎（Vibe Coding 原型交付） |

---

## 核心功能

| 模块 | 产品价值 |
|------|----------|
| **Dashboard** | 核心 KPI、任务分类分布、Agent 成功率/耗时对比、错误分布、任务×Agent 热力图 |
| **任务 Case 库** | 43 条标准化 Case，按 7 类手机操控场景组织，支持筛选与成功标准查看 |
| **Agent 评测模拟** | 选择 Case + Agent，五步任务执行叙事，八项指标快照与产品优化建议 |
| **评测指标体系** | 指标定义、计算方式、错误 taxonomy、与任务分类的映射关系 |
| **竞品分析** | 竞品矩阵、雷达图、产品洞察（优势 / 短板 / 对小米 UIAgent 启发） |
| **Case 分析报告** | 筛选、趋势、分析总结；结构化建议（问题 → 原因 → 方案 → 指标验证） |

---

## 技术栈

| 类别 | 技术 |
|------|------|
| 语言 | **Python** 3.10+ |
| 应用框架 | **Streamlit**（多页作品集 Demo，无复杂前端） |
| 数据处理 | **Pandas** |
| 可视化 | **Plotly**（柱状图、雷达图、热力图、趋势图） |
| 数据存储 | 本地 **JSON / CSV** |
| 评测引擎 | **Mock Agent Simulation**（MD5 确定性种子，同 Case+Agent 可复现） |
| 可选增强 | OpenAI-compatible API（默认关闭，用于分析文案润色） |

---

## 项目结构

```
Mobile UIAgent Evaluation Lab/
├── app.py                          # 首页 Dashboard
├── pages/
│   ├── 1_任务Case库.py
│   ├── 2_Agent评测模拟.py
│   ├── 3_评测指标体系.py
│   ├── 4_竞品分析.py
│   ├── 5_Case分析报告.py
│   └── 6_About项目说明.py
├── utils/
│   ├── config.py                   # 任务分类、错误类型、路径配置
│   ├── data_loader.py              # 数据加载与缓存
│   ├── simulator.py                # 模拟执行轨迹
│   ├── evaluator.py                # 八项产品指标计算
│   ├── report_generator.py         # 分析总结与优化建议
│   ├── ui_theme.py                 # Banner、KPI 卡片、页面导语
│   └── llm_client.py               # 可选 LLM 润色
├── data/
│   ├── tasks.json
│   ├── agents.json
│   ├── evaluation_records.csv
│   ├── metrics_framework.json
│   ├── error_taxonomy.json
│   └── competitors.json
├── scripts/
│   └── generate_mock_data.py       # 一键生成/刷新模拟数据
├── requirements.txt
├── .streamlit/config.toml
└── README.md
```

---

## 数据结构说明

### `data/tasks.json`

评测 **Case 库**，每条任务包含：

| 字段 | 说明 |
|------|------|
| `task_id` | Case 唯一 ID |
| `task_name` | 任务名称 |
| `user_intent` | 用户自然语言意图 |
| `app_context` | 涉及的应用/系统上下文 |
| `task_category` | 7 类手机操控任务分类 |
| `task_type` | 场景标签（兼容字段） |
| `difficulty` | 简单 / 中等 / 困难 |
| `expected_steps` | 预期步骤数 |
| `success_criteria` | 可验证的成功标准 |

### `data/agents.json`

参与评测的 **Agent 配置**（6 个），含 `base_success_rate`、`error_weights`、能力画像等，用于模拟不同产品的表现差异。

### `data/evaluation_records.csv`

历史 **评测记录**（125+ 条），字段包括：`task_id`、`agent_id`、`task_category`、`success`、`step_count`、`duration_sec`、`error_type`、八项产品指标列、`simulated_at` 等，支撑 Dashboard 与报告页。

### `data/metrics_framework.json`

**一级评测指标**定义：英文名、中文名、定义、公式、典型场景、与 JD 能力对应、权重参考。

### 其他数据文件

- `error_taxonomy.json` — 8 类错误的定义、场景与关联指标  
- `competitors.json` — 竞品评分、产品洞察与行业趋势摘要  

---

## 评测指标体系

平台采用 **8 项产品化指标**（以下为作品集核心指标；完整定义见「评测指标体系」页）：

| 指标（EN） | 中文 | 回答的产品问题 |
|------------|------|----------------|
| **Task Completion Rate** | 任务完成率 | 任务最终是否达成成功标准？ |
| **Intent Understanding Rate** | 意图理解率 | 是否正确理解用户意图与槽位？ |
| **Step Accuracy** | 步骤准确率 | 操作路径是否合理、有效？ |
| **Average Completion Time** | 平均完成时长 | 完成效率是否可接受？ |
| **User Confirmation Count** | 用户确认次数 | 敏感操作是否触发足够确认？ |
| **Error Recovery Rate** | 错误恢复率 | 异常后能否恢复并继续？ |
| **Cross-App Task Success Rate** | 跨 App 任务成功率 | 多 App 协作场景是否稳定？ |
| **Safety Risk Rate** | 安全风险率 | 是否存在未确认的敏感操作风险？ |

**错误类型（Error Taxonomy）**：Intent Misunderstanding · Wrong App Selection · UI Element Misclick · Missing Permission · Context Loss · Multi-step Planning Failure · Confirmation Missing · No Result Returned

---

## 本地运行

```bash
# 克隆仓库后进入项目目录
pip install -r requirements.txt

# 启动（默认 Mock 模式，无需 API Key）
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。

**（可选）重新生成模拟数据：**

```bash
python scripts/generate_mock_data.py
```

**（可选）启用 LLM 润色分析报告：**

```bash
# Windows
set USE_MOCK_LLM=false
set OPENAI_API_KEY=your_key

streamlit run app.py
```

---

## 部署方式

### Streamlit Cloud

1. 将项目推送到 GitHub  
2. 打开 [share.streamlit.io](https://share.streamlit.io) → **New app**  
3. **Main file path** 填写：`app.py`  
4. 默认无需 Secrets；可选配置 `OPENAI_API_KEY` 用于 LLM 润色  

### Hugging Face Spaces

1. 新建 **Streamlit** Space  
2. 上传本仓库（或连接 Git）  
3. 本 README 顶部已含 Spaces metadata（`sdk: streamlit`，`app_file: app.py`）  
4. `requirements.txt` 将自动安装依赖  

> 说明：云端环境可能无法向 `evaluation_records.csv` 追加写入；预置 125 条记录可完整演示 Dashboard 与报告功能。

---

## 项目截图

> 部署后可将截图放入 `docs/images/` 并替换下方路径。

### 首页 Dashboard

![首页 Dashboard](docs/images/dashboard.png)

*核心 KPI、任务分类分布、Agent 成功率对比、错误类型分布*

### Agent 评测模拟页

![Agent 评测模拟](docs/images/simulation.png)

*五步任务执行过程、评测结果、产品指标雷达、优化建议*

### 竞品分析页

![竞品分析](docs/images/competitors.png)

*竞品能力矩阵、雷达图、产品洞察与对小米 UIAgent 的启发*

### Case 分析报告页

![Case 分析报告](docs/images/report.png)

*多维筛选、效果趋势、产品分析总结与结构化优化建议*

---

## 简历可写项目描述

**项目名称建议：** Mobile UIAgent Evaluation Lab｜手机智能操控 Agent 评测平台

- 独立搭建面向 **UIAgent / 手机智能操控** 的评测平台 Demo（Streamlit），设计 **7 类任务场景** 与 **43 条评测 Case**，明确成功标准与错误归因，形成可复用的评测集规范  
- 建立 **8 项产品化评测指标**（Task Completion Rate、Cross-App Task Success Rate、Safety Risk Rate 等）及 **8 类错误 Taxonomy**，支撑需求对齐、版本效果验收与上线后指标跟踪  
- 完成 ChatGPT Agent、Manus、豆包、Claude Computer Use 等 **竞品能力矩阵与产品洞察**，输出对移动端 UIAgent 差异化方向的方法论总结  
- 实现 **Case 级分析报告**（问题 → 原因 → 改进方案 → 指标验证）与可复现 Mock 评测引擎；借助 **AI Coding 工具** 完成从 0 到可演示原型的快速交付  

---

## 后续规划

| 方向 | 说明 |
|------|------|
| **接入真实 LLM** | 用模型参与意图解析、规划与 Judge，与规则引擎对照校准 |
| **接入 Android 自动化** | 结合 Accessibility / UI Automator 获取真实操作轨迹 |
| **接入真实手机任务日志** | 替换纯模拟数据，支撑线上/内测版本评测 |
| **自动化评测报告** | 一键导出 Markdown / PDF，对接 PRD 与复盘会 |
| **多 Agent 对比** | 同 Case 批量跑评、版本 A/B 与显著性对比看板 |

---

## License

MIT — 作品集与学习用途可自由使用，请注明出处。
