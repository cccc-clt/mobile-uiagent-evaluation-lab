"""About — 作品集说明页。"""
import streamlit as st

from utils.ui_theme import inject_custom_css, render_page_header, render_product_banner, render_section, render_sidebar_info

st.set_page_config(page_title="About", page_icon="ℹ️", layout="wide")
inject_custom_css()
render_sidebar_info()

render_product_banner(
    title_en="Mobile UIAgent Evaluation Lab",
    subtitle_en="Portfolio Project · Xiaomi UIAgent Internship Direction",
    description_zh="这不是课程作业，而是一套有完整产品逻辑的评测体系 Demo — 专为 UIAgent 产品实习岗位设计",
    tags=["作品集", "UIAgent", "小米 JD 定向", "评测体系", "产品思维"],
)

render_page_header(
    "About · 项目说明",
    "",
    intro=(
        "本页为作品集导读：帮助面试官在 3 分钟内理解项目背景、能力映射与可直接写进简历的亮点。"
        "重点不是技术炫技，而是展示对 AI Agent 产品、评测方法论和数据驱动决策的理解深度。"
    ),
)

render_section("项目背景 · 为什么做这件事")
st.markdown(
    """
手机 UIAgent（智能操控 Agent）正在成为 AI 产品的下一个主战场：
用户希望用一句话完成点外卖、调系统设置、跨 App 办事。
但这类 Agent 的评测比传统 App 测试复杂得多——

- 「任务完成」的标准因场景而异，不是简单的 Pass / Fail
- 失败可能发生在意图理解层、App 选择层或 UI 操作层，归因需要分层
- 没有标准化的错误 Taxonomy，复盘就只能描述现象，找不到根因
- 没有量化指标，版本迭代就没有方向，需求评审就无法对齐

**Mobile UIAgent Evaluation Lab** 的回答是：建立一套从 Case 设计到指标定义、
从效果验收到产品决策的完整评测体系，让「Agent 好不好」变成可量化、可跟踪、可改进的问题。
"""
)

render_section("核心亮点 · 为什么值得写进简历")
col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
**评测体系设计**
- 43 条 Case，覆盖 7 类手机操控场景
- 每条 Case 含成功标准、错误归因标签、预期步骤
- 8 项产品化指标，每项都能回答一个明确的产品问题
- 8 类错误 Taxonomy，从现象定位到根因

**竞品调研深度**
- 5 款主流 AI Agent 的 7 维能力矩阵
- 不只是打分，而是分析技术路线差异
- 提炼对小米 UIAgent 差异化定位的具体策略
"""
    )
with col2:
    st.markdown(
        """
**产品决策链路**
- 失败 Case → 错误类型归因 → 根本原因分析
- 根本原因 → 产品改进方案 → 指标验证方式
- 完整呈现「从数据到 PRD」的思维过程

**快速原型交付**
- 借助 Claude / Cursor 完成架构与实现
- 零 API Key 稳定运行，支持 Streamlit Cloud 部署
- 可复现的评测引擎（MD5 种子），演示结果不飘移
"""
    )

st.divider()
render_section("简历写法 · 直接可用的 4 条 Bullet")
st.success(
    "**以下 4 条可直接粘贴到简历，根据需要删减**"
)
st.markdown(
    """
- 独立设计手机 UIAgent 评测平台（Streamlit），建立 7 类任务场景分类与 43 条标准化评测 Case，
  明确每条 Case 的成功标准与错误归因标签，形成可复用的评测集规范

- 系统设计 8 项产品化评测指标体系（Intent Understanding Rate、Task Completion Rate、
  Cross-App Task Success Rate 等）及 8 类错误 Taxonomy，覆盖需求评审对齐 →
  版本效果验收 → 上线后指标跟踪完整产品闭环

- 完成 ChatGPT Agent / Manus / 豆包 / Claude Computer Use 等 5 款主流 AI Agent 竞品调研，
  输出 7 维能力矩阵与对小米 UIAgent 的差异化定位建议（HyperOS 生态打通、安全确认机制设计）

- 实现失败 Case 驱动的结构化产品优化链路：错误 Taxonomy 归因 → 根本原因分析 →
  改进方案 → 指标验证，体现数据驱动迭代能力；借助 Claude / Cursor 完成快速原型交付
"""
)

st.divider()
render_section("JD 能力对照表")
st.markdown(
    """
| JD 能力要求 | 本项目的体现 | 对应页面 |
|-------------|------------|---------|
| UIAgent 手机智能操控 | 7 类任务场景 + 可复现模拟评测 | 任务 Case 库 · 评测模拟 |
| 竞品调研与行业趋势 | 5 款竞品矩阵 + 技术路线分析 + 产品洞察 | 竞品分析 |
| 评测体系 / 评测集设计 | 43 条 Case + 8 项指标定义 | 指标体系 · Case 库 |
| Case 分析 / 效果验收 | 五步执行叙事 + 失败归因 + 优化建议 | 评测模拟 · 分析报告 |
| 数据指标规范 / 效果跟踪 | 8 项指标公式 + Dashboard 趋势图 | 指标体系 · Dashboard |
| 产品需求梳理 → 落地 | Case → 指标 → 评测 → 建议完整链路 | 全部模块联动 |
| AI Coding 项目经验 | Claude / Cursor 辅助快速原型 | 技术架构 |
"""
)

render_section("技术栈")
st.markdown(
    """
| 层级 | 选型 | 选型原因 |
|------|------|---------|
| 应用框架 | Streamlit 1.49+ | 无前端代码，原型迭代快，部署简单 |
| 数据处理 | Pandas 2.0+ | 评测记录聚合与多维分析 |
| 可视化 | Plotly 5.18+ | 雷达图、热力图、趋势图 |
| 模拟引擎 | 纯 Python（MD5 种子） | 可复现，无随机漂移 |
| 数据存储 | JSON + CSV | 无服务器依赖，随仓库部署 |
| 可选增强 | OpenAI-compatible API | 默认关闭，不影响主流程 |
"""
)

render_section("后续规划 · 如果继续迭代")
st.markdown(
    """
1. **接入真实操作轨迹**：Accessibility API / 录屏 + OCR，替换模拟引擎，提升真实性
2. **Human Eval 校准**：引入人工标注，校准模拟评测与真人判断的偏差程度
3. **多版本 A/B 对比**：支持同一 Case 在不同 Agent 版本上的显著性检验
4. **HyperOS / 小爱深度 Case**：扩展小米生态特有场景，提升 JD 贴合度
5. **LLM-as-Judge**：用大模型替代规则引擎做裁判，与人工标注交叉校验
6. **评测报告一键导出**：生成 Markdown / PDF 格式评测报告，直接对接 PRD 工作流
"""
)

st.caption("模拟数据与竞品评分为方法论演示，基于公开资料归纳，不代表任何官方评测结果。")
