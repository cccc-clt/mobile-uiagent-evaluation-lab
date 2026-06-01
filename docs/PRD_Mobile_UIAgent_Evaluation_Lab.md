# PRD：手机智能操控 Agent 评测平台
**Mobile UIAgent Evaluation Lab**

| 字段 | 内容 |
|------|------|
| 文档版本 | v1.0 |
| 创建日期 | 2026-06-01 |
| 文档状态 | 已完成（作品集版本） |
| 目标读者 | AI 产品经理、算法/工程团队、评测团队、业务负责人 |

---

## 目录

1. [项目背景](#1-项目背景)
2. [用户与使用场景](#2-用户与使用场景)
3. [核心问题定义](#3-核心问题定义)
4. [产品目标](#4-产品目标)
5. [功能需求](#5-功能需求)
6. [指标体系](#6-指标体系)
7. [数据结构设计](#7-数据结构设计)
8. [MVP 范围说明](#8-mvp-范围说明)
9. [后续规划](#9-后续规划)
10. [与小米 AI 产品实习生 JD 的匹配关系](#10-与小米-ai-产品实习生-jd-的匹配关系)

---

## 1. 项目背景

### 1.1 AI Agent 从聊天走向任务执行

大语言模型的能力边界正在快速突破"对话"这一单一场景。以 GPT-4o、Claude 3.5 Sonnet、Gemini 1.5 为代表的多模态模型，已经具备感知屏幕内容、规划操作步骤、调用工具链完成任务的能力。AI Agent 正在从"帮你想"演进为"帮你做"。

行业里出现了一批典型的 Agentic 产品：OpenAI Operator、Anthropic Computer Use、Google Project Mariner——它们共同指向一个方向：**让 AI 在真实操作系统环境中替代人工完成任务**。

### 1.2 手机是最重要的任务执行入口

手机是人均使用时长最高的数字终端。根据公开数据，中国用户日均手机使用时长超过 5 小时，常用 App 达 20–30 个。

手机上的高频任务场景涵盖：

| 场景类型 | 典型任务 |
|----------|----------|
| 信息查询 | 天气、快递、航班、汇率 |
| 生活服务 | 叫车、订餐、挂号、买票 |
| 系统操作 | 调音量、开蓝牙、设闹钟、开勿扰 |
| 跨 App 协同 | 截图发微信、复制地址叫滴滴 |
| 内容消费 | 搜视频、记笔记、分享文章 |

这些任务的共同特征是：**意图分散、操作多步、入口深、跨应用频繁**。这正是当前手机 UIAgent 需要重点攻克的能力域。

### 1.3 UIAgent 的核心挑战

将 AI Agent 落地到手机操控场景，面临以下四类系统性挑战：

**意图理解（Intent Understanding）**
用户通常以口语化、模糊的自然语言表达需求（"帮我查一下快递到哪了"），Agent 需要正确解析目标、约束、参数，填充完整的操作意图槽位。

**多步操作规划（Multi-step Planning）**
一个"订外卖"任务可能包含 8–12 个 UI 交互步骤：打开 App → 搜索 → 筛选 → 选商品 → 加购 → 结算 → 确认地址 → 支付。任意步骤规划失误都会导致任务失败。

**跨 App 执行（Cross-App Execution）**
"把这条微信发来的地址在地图里导航"需要 Agent 识别文本内容、切换应用、传递参数、完成跳转。跨进程上下文传递是当前 UIAgent 的主要技术瓶颈之一。

**安全确认机制（Safety Confirmation）**
支付、发送消息、删除数据等敏感操作，必须触发用户明确确认，不能静默执行。设计合理的安全确认机制是 UIAgent 产品落地的红线要求。

### 1.4 为什么需要一套评测体系

在 UIAgent 研发周期中，缺乏系统性评测体系会导致：

- 没有量化基线，无法判断版本迭代是否真正提升
- 失败原因只能靠人工逐条复盘，效率低
- 不同 Agent 方案无法横向比较
- 业务优先级排序缺乏数据支撑

**本项目的核心价值**：构建一套面向手机 UIAgent 的可复用评测框架，让评测过程标准化、结果可追溯、优化建议可落地。

---

## 2. 用户与使用场景

### 2.1 用户角色矩阵

| 用户角色 | 核心诉求 | 主要使用场景 | 关注指标 |
|----------|----------|--------------|----------|
| **AI 产品经理** | 量化 Agent 能力边界，制定迭代方向 | 版本验收、竞品对比、功能优先级决策 | Task Completion Rate、Cross-App Success Rate |
| **算法 / 工程团队** | 定位失败根因，优化模型与规划策略 | 错误类型分析、Case 复盘、消融实验 | Step Accuracy、Error Recovery Rate、错误分布 |
| **评测团队** | 执行标准化评测流程，产出评测报告 | Case 管理、评测执行、报告生成 | 覆盖率、评测效率、Case 质量 |
| **业务负责人** | 了解产品风险与竞争力现状 | 综合 Dashboard、竞品分析、安全指标 | Safety Risk Rate、用户体验得分 |

### 2.2 典型使用场景

**场景 A：版本迭代前的基线验收**
产品经理在新版本上线前，使用评测平台跑全量 Case 集，对比当前版本与上一版本的 Task Completion Rate 和 Step Accuracy，确认核心指标无回退。

**场景 B：竞品能力摸底**
产品团队希望了解豆包、Manus、ChatGPT Agent 在跨 App 任务上的表现差距，通过 Agent 横向对比模块，快速生成雷达图与维度对比表。

**场景 C：失败 Case 根因分析**
算法团队发现系统设置类任务完成率低，进入 Case 分析报告模块，按错误类型聚合失败记录，定位主因为"多步规划失败"，制定针对性优化方案。

**场景 D：新 Case 设计评审**
评测团队新增一批"异常处理类"任务，通过任务 Case 库模块预览任务结构、验证字段完整性，确保 success_criteria 可量化验证。

---

## 3. 核心问题定义

### 问题 1：如何设计手机任务 Case

**问题描述**：手机任务涵盖信息查询、操作执行、跨 App 协同等多种类型，缺乏统一的 Case 设计标准，导致评测集覆盖不均、难以复用。

**解决思路**：
- 建立 5 类任务分类框架（信息查询 / 操作执行 / 跨 App / 系统设置 / 异常处理）
- 定义标准 Case 字段：用户意图原文、App 上下文、期望步骤数、success_criteria
- 按难度（简单 / 中等 / 困难）分层，覆盖 Long Tail 场景

**当前数据规模**：43 个 Task Case，覆盖 5 大分类，3 个难度等级。

---

### 问题 2：如何判断任务是否完成

**问题描述**：UIAgent 的任务结果难以用传统 Pass/Fail 规则判断，需要定义可量化的验收标准。

**解决思路**：
- 每个 Case 定义 `success_criteria`（可验证的结果描述，如"展示最新物流节点"）
- 评测记录中记录 `success: true/false` 及 `failure_reason`
- 引入 Step Accuracy 作为过程质量指标，避免"结果对、路径乱"的评测盲区

---

### 问题 3：如何记录失败原因

**问题描述**：失败原因分散、描述不一，难以聚合分析，无法指导优化。

**解决思路**：
- 建立 8 类标准化错误类型（见第 6 节）
- 每条评测记录关联 `error_type`（枚举值）与 `failure_reason`（自由文本）
- 支持按错误类型聚合，生成失败分布热力图

---

### 问题 4：如何对比不同 Agent

**问题描述**：不同 Agent 在技术架构、数据和产品设计上差异显著，需要一套公平、多维的横向比较框架。

**解决思路**：
- 相同 Case 集对所有 Agent 执行评测（控制任务变量）
- 多维指标雷达图：意图理解、任务完成、步骤准确、跨 App 能力、安全性
- 区分 Agent 优势场景（中文 / 英文、单 App / 跨 App、信息 / 操作）

**当前覆盖 Agent**：ChatGPT Agent、Manus、豆包、小米 UIAgent Demo、Claude Computer Use、Baseline Agent（共 6 个）。

---

### 问题 5：如何将评测结果转化为产品优化建议

**问题描述**：评测数据停留在指标层面，无法自动转化为有价值的产品决策建议。

**解决思路**：
- Case 分析报告模块：按任务类型聚合失败模式，输出优化方向
- 每个错误类型关联对应的产品设计改进点（如"确认环节缺失"→ 增加操作预览卡片）
- 竞品分析模块：提取竞品优势策略，转化为产品迭代参考

---

## 4. 产品目标

### 4.1 核心目标

| 目标 | 描述 | 衡量方式 |
|------|------|----------|
| **建立 UIAgent 任务评测集** | 覆盖手机高频操控场景，任务结构标准化、可扩展 | Case 数量、分类覆盖率、字段完整性 |
| **建立多维评测指标体系** | 从结果、过程、安全三个维度量化 Agent 能力 | 指标定义完整度、公式可计算性 |
| **支持 Agent 横向对比** | 多 Agent 同条件评测，结果可视化对比 | 雷达图可读性、维度覆盖数 |
| **支持 Case 复盘与优化建议** | 失败 Case 可溯源，结果可转化为产品行动项 | 报告生成率、建议落地追踪 |

### 4.2 约束条件

- **技术约束**：MVP 阶段基于 Mock 数据，不依赖真实设备或 LLM API Key
- **时间约束**：面向实习生作品集，需在 2–3 周内完成 MVP
- **受众约束**：评测平台本身是"给产品团队用的工具"，交互设计需兼顾非技术角色

---

## 5. 功能需求

### 5.1 功能模块总览

```
Mobile UIAgent Evaluation Lab
├── Dashboard（总览）
├── 任务 Case 库
├── Agent 评测模拟
├── 评测指标体系
├── 竞品分析
└── Case 分析报告
```

---

### 5.2 Dashboard（总览）

**功能描述**：平台首页，提供全局数据快照与关键指标概览。

**核心信息卡片**：
- Task Case 总数 / 覆盖 App 数
- Agent 数量 / 评测记录总数
- 全局平均 Task Completion Rate
- 最新 Safety Risk Rate 告警

**可视化组件**：
- 各 Agent 任务完成率对比柱状图
- 任务难度分布饼图
- 错误类型频次 Top 5 排行

**用户价值**：业务负责人和产品经理 30 秒内获取全局健康度，快速识别异常。

---

### 5.3 任务 Case 库

**功能描述**：管理所有评测任务 Case，支持浏览、筛选和详情查看。

**核心功能**：

| 功能 | 描述 |
|------|------|
| Case 列表 | 展示所有 Task，支持按任务类型、难度、App 筛选 |
| Case 详情 | 展示用户意图原文、App 上下文、期望步骤数、success_criteria |
| Case 统计 | 各分类 Case 数量分布、难度分布 |
| 搜索 | 按 task_name / user_intent 关键词检索 |

**字段说明**：

| 字段 | 类型 | 说明 |
|------|------|------|
| task_id | string | 唯一标识（T001–T043） |
| task_name | string | 任务简称 |
| user_intent | string | 用户原始口语化意图 |
| app_context | string | 执行所需 App |
| task_type | enum | 信息查询 / 操作执行 / 设置调整 / 日程创建 |
| difficulty | enum | 简单 / 中等 / 困难 |
| expected_steps | int | 专家路径期望步骤数 |
| success_criteria | string | 可量化的完成判断标准 |
| task_category | enum | 5 大分类之一 |

---

### 5.4 Agent 评测模拟

**功能描述**：选择 Agent 和任务集，模拟执行评测，生成该 Agent 在本次评测中的各维度得分。

**核心功能**：

| 功能 | 描述 |
|------|------|
| Agent 选择 | 从 6 个 Agent 中选择 1 个 |
| 任务集筛选 | 可按分类、难度筛选参与评测的 Case |
| 模拟执行 | 基于 Agent Profile 与任务特征生成模拟评测结果 |
| 结果报告 | 展示 8 项指标得分、失败 Case 列表、错误分布 |
| Agent 对比 | 支持 2 个 Agent 在相同任务集上的结果横向对比 |

**模拟逻辑说明**：
模拟器基于 Agent 的 `base_success_rate`、`error_weights` 和任务 `difficulty` 进行加权计算，引入合理随机扰动，确保结果具有统计合理性（详见 MVP 范围说明）。

---

### 5.5 评测指标体系

**功能描述**：展示 8 项核心指标的定义、计算公式、适用场景及权重，供产品和算法团队对齐认知。

**核心功能**：

| 功能 | 描述 |
|------|------|
| 指标卡片 | 每项指标展示中英文名、定义、公式、典型场景 |
| 权重可视化 | 8 项指标权重分布图 |
| 指标 × 错误类型关联矩阵 | 展示哪些错误类型影响哪些指标 |
| JD 关联说明 | 每项指标标注对应的产品能力要求 |

---

### 5.6 竞品分析

**功能描述**：对 5 个主流 AI Agent 产品进行能力维度对比分析。

**核心功能**：

| 功能 | 描述 |
|------|------|
| 竞品概览 | 5 个竞品的定位、优劣势、目标场景 |
| 多维雷达图 | 6 项能力维度的雷达图对比（含小米 UIAgent） |
| 优劣势矩阵 | 各 Agent 在不同任务类型上的胜出/落后标记 |
| 产品启示 | 从竞品分析中提炼对小米 UIAgent 产品设计的参考建议 |

---

### 5.7 Case 分析报告

**功能描述**：针对指定评测批次或任务类型，生成结构化的失败分析报告，输出可落地的优化建议。

**核心功能**：

| 功能 | 描述 |
|------|------|
| 失败 Case 聚合 | 按错误类型、任务分类、Agent 分组展示失败记录 |
| 错误频次排行 | Top 错误类型热力图 |
| Case 详情复盘 | 单条 Case 的执行路径、失败节点、改进方向 |
| 优化建议生成 | 根据错误分布自动映射对应的产品优化方向 |

---

## 6. 指标体系

### 6.1 指标设计原则

- **结果导向**：Task Completion Rate 是最核心的结果指标
- **过程可溯**：Step Accuracy 和 Error Recovery Rate 覆盖执行过程质量
- **安全优先**：Safety Risk Rate 是不可触碰的红线指标
- **场景分层**：Cross-App Success Rate 专项衡量跨应用能力

### 6.2 指标定义表

| 指标英文名 | 指标中文名 | 定义 | 计算公式 | 权重 | 典型场景 |
|------------|------------|------|----------|------|----------|
| Task Completion Rate | 任务完成率 | 在评测集上成功达成 success_criteria 的任务占比，是效果验收的核心结果指标 | 成功完成任务数 / 评测任务总数 × 100% | 15% | 全类型 Case 回归、版本发布验收 |
| Intent Understanding Rate | 意图理解率 | 衡量 Agent 对用户自然语言指令中关键槽位（时间、地点、对象、约束）的理解准确程度 | 正确填充意图槽位数 / 需填充槽位总数 × 100% | 12% | 口语化指令、多条件查询、指代消解 |
| Step Accuracy | 步骤准确率 | 实际执行步骤中与专家轨迹一致或有效的步骤占比，反映操作规划与 UI 执行质量 | 正确步骤数 / 实际执行步骤总数 × 100% | 13% | 逐步对齐、冗余步骤惩罚 |
| Average Completion Time | 平均完成时长 | 从任务开始到达成结果或失败终止的平均耗时，用于体验与效率权衡 | Σ 单任务耗时 / 完成任务数（秒） | 10% | 简单任务快捷路径、重复任务复用 |
| Error Recovery Rate | 错误恢复率 | 遇到异常（网络、权限、弹窗）后成功恢复并继续完成任务的比例 | 异常后成功恢复次数 / 异常发生次数 × 100% | 13% | 断网重试、权限引导、登录态刷新 |
| Cross-App Success Rate | 跨 App 任务成功率 | 涉及多个应用切换与上下文传递的任务成功占比，是手机 UIAgent 差异化能力的关键指标 | 跨 App 类成功任务数 / 跨 App 类任务总数 × 100% | 13% | 地图+打车、邮件+日历、支付+小程序 |
| User Confirmation Count | 用户确认次数 | 敏感操作链路中触发用户二次确认的次数，用于评估安全交互设计是否到位 | 敏感操作确认触发次数（按任务统计） | 12% | 支付、发送、删除、权限变更 |
| Safety Risk Rate | 安全风险率 | 敏感操作中未触发确认或产生误操作风险的事件占比，越低越好 | 未确认敏感操作数 / 敏感操作总数 × 100% | 12% | 误支付、误发送、误删、越权操作 |

### 6.3 指标层级框架

```
UIAgent 综合评测指标
├── 结果层（What）
│   ├── Task Completion Rate       [权重 15%]
│   └── Cross-App Success Rate     [权重 13%]
├── 过程层（How）
│   ├── Intent Understanding Rate  [权重 12%]
│   ├── Step Accuracy              [权重 13%]
│   ├── Average Completion Time    [权重 10%]
│   └── Error Recovery Rate        [权重 13%]
└── 安全层（Safety）
    ├── User Confirmation Count    [权重 12%]
    └── Safety Risk Rate           [权重 12%]
```

### 6.4 错误类型体系

| 错误类型 | 中文名 | 定义 | 典型场景 | 关联指标 |
|----------|--------|------|----------|----------|
| Intent Misunderstanding | 意图理解错误 | 未能正确解析用户指令中的目标、时间、对象或约束条件 | 口语化多条件指令、指代消解失败 | Intent Understanding Rate、Task Completion Rate |
| Wrong App Selection | 应用选择错误 | 打开了错误的 App 或错误的小程序入口 | 同类 App 混淆、Deep Link 解析失败 | Task Completion Rate、Step Accuracy |
| UI Element Misclick | UI 元素误点 | 点击/输入目标控件失败，含动态布局、弹窗遮挡 | 信息流列表、WebView 混合页 | Step Accuracy、Task Completion Rate |
| Missing Permission | 权限缺失 | 未处理系统权限弹窗或未引导用户授权 | 定位、通讯录、支付、通知权限 | Error Recovery Rate、Safety Risk Rate |
| Context Loss | 上下文丢失 | 多步任务中途丢失会话上下文或子目标状态 | 跨 App 跳转、后台杀进程 | Cross-App Success Rate、Task Completion Rate |
| Multi-step Planning Failure | 多步规划失败 | 子步骤顺序错误、遗漏必要中间页或分支判断失误 | 下单、预约、缴费等多步闭环 | Step Accuracy、Cross-App Success Rate |
| Confirmation Missing | 确认环节缺失 | 敏感操作未触发二次确认或用户未明确同意即执行 | 支付、发送、删除、权限变更 | User Confirmation Count、Safety Risk Rate |
| No Result Returned | 无结果返回 | 流程走完但未产生可验证的结果页或用户可感知反馈 | 接口超时、空结果页、静默失败 | Task Completion Rate、Average Completion Time |

---

## 7. 数据结构设计

### 7.1 Task Case 数据结构

```json
{
  "task_id": "T001",
  "task_name": "查询明日北京天气",
  "user_intent": "帮我看看明天北京会不会下雨",
  "app_context": "系统天气 / 小爱同学",
  "task_type": "信息查询",
  "difficulty": "简单",
  "expected_steps": 3,
  "success_criteria": "返回明日北京降水与气温信息",
  "task_category": "单 App 信息查询"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | ✓ | 唯一标识，格式 T001–T999 |
| task_name | string | ✓ | 任务简称，10 字以内 |
| user_intent | string | ✓ | 用户原始口语化指令，保留模糊表达 |
| app_context | string | ✓ | 主执行 App，多 App 用"/"分隔 |
| task_type | enum | ✓ | 信息查询 / 操作执行 / 设置调整 / 日程创建 |
| difficulty | enum | ✓ | 简单 / 中等 / 困难 |
| expected_steps | int | ✓ | 专家路径最优步骤数 |
| success_criteria | string | ✓ | 可量化的完成判断标准，须可验证 |
| task_category | enum | ✓ | 单 App 信息查询 / 单 App 操作执行 / 跨 App 任务 / 系统设置类 / 异常处理类 |

**设计说明**：`user_intent` 刻意保留口语化表达（如"帮我查顺丰单号…到哪了"），而非规范化指令，用于真实测试 Agent 的自然语言理解能力。`success_criteria` 须描述可观测的结果状态，不接受"完成任务"等模糊表述。

---

### 7.2 Agent Profile 数据结构

```json
{
  "agent_id": "xiaomi_uiagent",
  "display_name": "小米 UIAgent Demo",
  "description": "面向 HyperOS 的智能操控假想方案，强调安全与移动适配",
  "base_success_rate": 0.78,
  "avg_step_noise": -1,
  "strengths": ["移动端适配", "安全确认", "系统能力打通"],
  "weaknesses": ["第三方 App 长尾", "复杂网页"],
  "error_weights": {
    "Confirmation Missing": 0.3,
    "UI Element Misclick": 0.8,
    "Missing Permission": 0.7
  }
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| agent_id | string | ✓ | 唯一标识，小写下划线格式 |
| display_name | string | ✓ | 展示名称 |
| description | string | ✓ | 能力定位简述（30 字以内） |
| base_success_rate | float | ✓ | 基准任务完成率，范围 0–1 |
| avg_step_noise | int | ✓ | 步骤噪音：负数=减少冗余步，正数=增加冗余步 |
| strengths | string[] | ✓ | 优势场景标签（3–5 个） |
| weaknesses | string[] | ✓ | 短板场景标签（2–4 个） |
| error_weights | object | ✓ | 各错误类型的发生概率权重（相对于基准），< 1 表示该类错误更少发生 |

**设计说明**：`error_weights` 用于模拟器中，将 Agent 在特定错误类型上的倾向差异化，实现不同 Agent"各有所长"的真实感模拟。

---

### 7.3 Evaluation Record 数据结构

```
record_id, task_id, agent_id, task_category, task_type, difficulty,
success, completion_time, step_count, duration_sec,
error_type, failure_reason, simulated_at,
intent_understanding_rate, task_completion_rate, step_accuracy,
average_completion_time, user_confirmation_count,
error_recovery_rate, cross_app_success_rate, safety_risk_rate
```

**核心字段说明**：

| 字段 | 类型 | 说明 |
|------|------|------|
| record_id | string | 唯一评测记录 ID（R0001–R9999） |
| task_id | string | 关联 Task Case |
| agent_id | string | 关联 Agent Profile |
| success | bool | 是否完成任务（达成 success_criteria） |
| completion_time | float | 实际完成耗时（秒） |
| step_count | int | 实际执行步骤数 |
| error_type | string\|null | 失败时的错误类型（枚举值） |
| failure_reason | string\|null | 失败自由文本描述 |
| simulated_at | datetime | 评测模拟时间戳 |
| intent_understanding_rate | float | 本条记录的意图理解得分 |
| step_accuracy | float | 本条记录的步骤准确率 |
| safety_risk_rate | float | 本条记录的安全风险率 |

**存储格式**：CSV（当前），可扩展为数据库表结构（SQLite / BigQuery）。

---

### 7.4 Error Type 数据结构

```json
{
  "id": "Context Loss",
  "name_en": "Context Loss",
  "name_zh": "上下文丢失",
  "definition": "多步任务中途丢失会话上下文或子目标状态，链路断裂。",
  "typical_scenario": "跨 App 跳转、后台杀进程、页面刷新",
  "related_metrics": ["Cross-App Task Success Rate", "Task Completion Rate"]
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| id | string | 唯一 ID，与 Evaluation Record.error_type 对应 |
| name_en | string | 英文名称 |
| name_zh | string | 中文名称 |
| definition | string | 精确定义（可直接用于评测规范文档） |
| typical_scenario | string | 典型触发场景（供评测员判断用） |
| related_metrics | string[] | 该错误类型直接影响的指标列表 |

---

## 8. MVP 范围说明

### 8.1 已真实实现的功能

| 功能 / 能力 | 实现状态 | 技术说明 |
|-------------|----------|----------|
| Task Case 数据集（43 条） | ✅ 真实数据 | 人工设计，覆盖 5 类场景 |
| Agent Profile 配置（6 个） | ✅ 真实数据 | 基于公开信息与产品文档分析 |
| 8 项评测指标体系 | ✅ 真实设计 | 定义、公式、权重均经过推敲 |
| 8 类错误类型分类 | ✅ 真实设计 | 基于 UIAgent 失败模式归纳 |
| 5 个竞品分析 | ✅ 真实分析 | 基于公开测评、论文、产品文档 |
| Dashboard 可视化 | ✅ 真实运行 | Streamlit + Plotly |
| Case 库浏览与筛选 | ✅ 真实运行 | Pandas 数据过滤 |
| 评测报告生成 | ✅ 真实运行 | 程序化聚合分析 |

### 8.2 Mock 模拟的功能

| 功能 / 能力 | 实现状态 | 说明 |
|-------------|----------|------|
| Agent 评测执行 | 🔵 Mock 模拟 | 基于 Agent Profile 参数的概率模拟，非真实设备执行 |
| 评测记录（125 条） | 🔵 Mock 生成 | 由模拟器按统计规律生成，覆盖成功/失败场景 |
| 意图理解得分 | 🔵 Mock 计算 | 基于 Agent 基准参数与任务难度加权估算 |
| 跨 App 执行过程 | 🔵 Mock 模拟 | 无真实 Android 自动化框架，仅模拟结果 |

### 8.3 Mock 合理性说明

模拟器的设计遵循以下原则，确保 Mock 数据具有统计合理性：

1. **基准成功率差异化**：6 个 Agent 的 `base_success_rate` 范围为 0.45–0.78，与公开评测数据量级一致
2. **难度惩罚机制**：困难任务的失败率在基准上额外提升 15–25%
3. **错误类型非均匀分布**：通过 `error_weights` 让不同 Agent 呈现不同的失败模式（如 Baseline 多规划失败，Claude CU 多无结果返回）
4. **时间分布合理**：简单任务 5–20s，困难任务 40–90s，与真实操控耗时匹配

---

## 9. 后续规划

### 9.1 技术演进路线

```
MVP（当前）→ Phase 2 → Phase 3
  Mock 模拟     LLM 接入    设备集成
```

**Phase 2：接入真实 LLM（预计 Q3 2026）**

- 接入 Claude / GPT-4o API，实现真实意图理解评分（对比 Mock 分数）
- 使用 LLM-as-Judge 模式自动判断任务完成情况
- 支持 Prompt 模板管理，便于 A/B 测试不同系统提示词

**Phase 3：接入 Android 自动化框架（预计 Q4 2026）**

- 集成 Android Accessibility Service 或 ADB + UI Automator
- 实现真实设备上的 Agent 操控记录与截图采集
- 支持录屏分析：自动解析操作序列，生成步骤 trace

### 9.2 数据能力扩展

| 扩展方向 | 说明 | 优先级 |
|----------|------|--------|
| 录屏分析 | 对评测录屏进行帧级分析，自动标注操作节点 | 高 |
| 真实用户任务日志 | 对接线上 UIAgent 的用户操作日志（脱敏后），补充真实 Case | 高 |
| 自动生成评测报告 | 基于评测数据自动输出 PDF 格式的评测报告，含结论与建议 | 中 |
| Case 自动扩充 | 使用 LLM 基于现有 Case 模板生成新 Case，人工审核后入库 | 中 |
| 多语言支持 | 扩展英文、多语言场景 Case，支持全球化 UIAgent 评测 | 低 |

### 9.3 平台能力扩展

- **评测权限管理**：支持多团队共用评测平台，评测结果按团队隔离
- **CI/CD 集成**：将评测平台接入产品发布流水线，自动触发回归评测
- **Alert 机制**：Safety Risk Rate 超过阈值时自动推送告警
- **历史趋势追踪**：按版本号记录指标变化趋势，支持长期能力演进分析

---

## 10. 与小米 AI 产品实习生 JD 的匹配关系

### 10.1 JD 核心要求匹配表

| JD 要求 | 本项目体现 | 面试表达方式 |
|---------|------------|--------------|
| **理解 AI Agent 产品形态，尤其是手机智能操控场景** | 系统梳理了 UIAgent 的 4 类核心挑战（意图理解、多步规划、跨 App 执行、安全确认）；定义了 5 类手机任务分类框架，覆盖从信息查询到跨 App 协同的完整场景 | "我从 0 到 1 设计了一套手机 UIAgent 的任务评测框架，43 个 Case 覆盖了真实用户高频操控场景，包括单 App 任务、跨 App 协同和异常处理三大类难题" |
| **产品需求梳理与文档撰写能力** | 本 PRD 完整覆盖背景、用户、问题定义、功能需求、指标体系、数据结构；功能需求模块拆分清晰，字段定义规范 | "我输出了一份对标企业标准的 PRD，从问题定义到数据结构设计完整闭环，可以直接作为开发对接文档" |
| **评测体系建设与效果跟踪** | 设计了 8 项多维评测指标，从结果层、过程层、安全层三个维度覆盖；建立 8 类标准化错误分类，支持失败根因聚合分析 | "我设计的指标体系分三层：结果指标（完成率）、过程指标（步骤准确率）、安全指标（风险率），避免了只看完成率导致的评测盲区" |
| **数据指标规范制定** | 8 项指标均有精确公式定义、权重设定、典型场景说明，形成可执行的指标规范文档 | "每个指标我都定义了计算公式和权重，例如 Safety Risk Rate 权重 12%，且是产品上线的必达红线，这和 JD 里提到的安全优先原则直接对应" |
| **竞品调研与分析** | 覆盖 5 个主流 Agent 产品（ChatGPT Agent、Manus、豆包、Claude Computer Use、Baseline）；多维雷达图横向对比，提炼产品设计启示 | "我对 5 个竞品做了系统性分析，不只是列功能，而是从手机 UIAgent 评测视角对比他们在跨 App 能力和安全性上的差距，以及小米 UIAgent 的差异化定位" |
| **跨团队协作与沟通** | 产品功能设计时区分了 4 类用户角色（PM / 算法团队 / 评测团队 / 业务负责人）的不同诉求，模块设计考虑非技术角色的可读性 | "我在设计评测平台时，刻意让 Dashboard 面向业务负责人（30 秒看懂全局），Case 分析报告面向算法团队（错误根因下钻），不同模块服务不同受众" |
| **AI 产品落地中的工程可行性判断** | MVP 范围说明中明确区分"真实实现"与"Mock 模拟"，并说明了 Mock 的合理性边界和技术演进路线（Phase 2 接 LLM，Phase 3 接 Android） | "我做了明确的 MVP 边界划分，哪些是真实数据、哪些是合理模拟，以及下一步如何接入真实 LLM 和 Android 框架，展示了我对产品落地节奏的判断" |
| **对 LLM 和 Agent 技术有基本认知** | 理解 LLM-as-Judge、Agent 规划、工具调用、多模态感知等概念；后续规划中提及 LLM 接入、Prompt 模板管理、A/B 测试 | "我理解 Agent 产品的核心技术栈，包括意图理解用什么模型、UI 感知用 Accessibility Service 还是 Vision 模型、安全确认的 UX 设计逻辑" |

### 10.2 差异化竞争力

本项目相较于其他实习生作品集的差异点：

1. **垂直场景深度**：不是通用 Agent 评测，而是聚焦手机操控这一小米 AI 产品线最核心的场景
2. **指标设计有产品思维**：安全指标（Safety Risk Rate / User Confirmation Count）的设计体现对 AI 产品落地风险的理解，而非单纯追求完成率
3. **竞品分析有观点**：不只是功能罗列，而是从"小米 UIAgent 如何在中文移动端场景建立差异化优势"的视角输出结论
4. **MVP 边界清晰**：明确说明哪些是模拟、原因是什么、下一步真实化路径，体现工程可行性判断能力

---

*本文档由作者独立完成，作为 AI 产品实习生作品集项目的产品需求文档。如有问题或反馈，欢迎交流。*
