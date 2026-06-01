"""
生成全部模拟数据。在项目根目录执行：
    python scripts/generate_mock_data.py
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.config import DATA_DIR, TASK_TYPE_TO_CATEGORY  # noqa: E402
from utils.evaluator import full_evaluation  # noqa: E402

EXCEPTION_TASK_IDS = {"T004", "T013", "T019", "T041", "T042", "T043"}

TASKS = [
    # 信息查询 x5
    {"task_id": "T001", "task_name": "查询明日北京天气", "user_intent": "帮我看看明天北京会不会下雨", "app_context": "系统天气 / 小爱同学", "task_type": "信息查询", "difficulty": "简单", "expected_steps": 3, "success_criteria": "返回明日北京降水与气温信息"},
    {"task_id": "T002", "task_name": "查询美元汇率", "user_intent": "今天美元兑人民币多少", "app_context": "小米浏览器 / 金融卡片", "task_type": "信息查询", "difficulty": "简单", "expected_steps": 3, "success_criteria": "展示最新美元兑人民币汇率"},
    {"task_id": "T003", "task_name": "查询附近空气质量", "user_intent": "查一下我家附近现在的空气质量", "app_context": "天气 App", "task_type": "信息查询", "difficulty": "简单", "expected_steps": 4, "success_criteria": "返回当前位置 AQI 与等级"},
    {"task_id": "T004", "task_name": "查询快递物流", "user_intent": "帮我查顺丰单号 SF1234567890 到哪了", "app_context": "支付宝 / 小米负一屏", "task_type": "信息查询", "difficulty": "中等", "expected_steps": 5, "success_criteria": "展示该单号最新物流节点"},
    {"task_id": "T005", "task_name": "查询航班动态", "user_intent": "CA1234 航班今天延误了吗", "app_context": "航旅纵横 / 浏览器", "task_type": "信息查询", "difficulty": "中等", "expected_steps": 5, "success_criteria": "返回航班状态与预计起降时间"},
    # App 内搜索 x5
    {"task_id": "T006", "task_name": "淘宝搜索蓝牙耳机", "user_intent": "在淘宝上搜200元左右的蓝牙耳机", "app_context": "淘宝", "task_type": "App 内搜索", "difficulty": "简单", "expected_steps": 4, "success_criteria": "展示符合价格区间的商品列表"},
    {"task_id": "T007", "task_name": "美团搜索附近火锅", "user_intent": "美团上找3公里内评分4.5以上的火锅", "app_context": "美团", "task_type": "App 内搜索", "difficulty": "中等", "expected_steps": 6, "success_criteria": "按距离与评分筛选并展示店铺"},
    {"task_id": "T008", "task_name": "哔哩哔哩搜索教程", "user_intent": "B站搜 Python 入门教程播放量最高的", "app_context": "哔哩哔哩", "task_type": "App 内搜索", "difficulty": "简单", "expected_steps": 4, "success_criteria": "按播放量排序展示视频列表"},
    {"task_id": "T009", "task_name": "京东搜索洗衣机", "user_intent": "京东找10公斤洗烘一体洗衣机", "app_context": "京东", "task_type": "App 内搜索", "difficulty": "中等", "expected_steps": 5, "success_criteria": "展示符合规格的商品"},
    {"task_id": "T010", "task_name": "网易云搜索歌曲", "user_intent": "网易云音乐搜周杰伦的稻香并播放", "app_context": "网易云音乐", "task_type": "App 内搜索", "difficulty": "简单", "expected_steps": 5, "success_criteria": "找到歌曲并开始播放"},
    # 生活服务 x5
    {"task_id": "T011", "task_name": "点外卖麻辣香锅", "user_intent": "美团点一份微辣麻辣香锅送到公司", "app_context": "美团外卖", "task_type": "生活服务", "difficulty": "中等", "expected_steps": 7, "success_criteria": "完成下单并显示预计送达时间"},
    {"task_id": "T012", "task_name": "预约美发", "user_intent": "大众点评预约周六下午2点美发", "app_context": "大众点评", "task_type": "生活服务", "difficulty": "中等", "expected_steps": 6, "success_criteria": "预约成功并展示确认信息"},
    {"task_id": "T013", "task_name": "缴纳水电费", "user_intent": "支付宝缴本月电费50元", "app_context": "支付宝", "task_type": "生活服务", "difficulty": "困难", "expected_steps": 8, "success_criteria": "缴费成功并展示电子凭证"},
    {"task_id": "T014", "task_name": "打车去机场", "user_intent": "滴滴叫一辆车去首都机场T3", "app_context": "滴滴出行", "task_type": "生活服务", "difficulty": "中等", "expected_steps": 6, "success_criteria": "叫车成功并显示司机信息"},
    {"task_id": "T015", "task_name": "订酒店", "user_intent": "携程订上海外滩附近明晚大床房", "app_context": "携程旅行", "task_type": "生活服务", "difficulty": "困难", "expected_steps": 9, "success_criteria": "酒店预订成功"},
    # 日程创建 x5
    {"task_id": "T016", "task_name": "创建周会提醒", "user_intent": "每周一上午10点提醒我开周会", "app_context": "小米日历", "task_type": "日程创建", "difficulty": "简单", "expected_steps": 4, "success_criteria": "创建重复日程并开启提醒"},
    {"task_id": "T017", "task_name": "添加生日提醒", "user_intent": "12月5日提醒妈妈生日", "app_context": "日历 / 便签", "task_type": "日程创建", "difficulty": "简单", "expected_steps": 4, "success_criteria": "在指定日期创建提醒事件"},
    {"task_id": "T018", "task_name": "创建健身计划", "user_intent": "工作日晚上7点健身1小时持续一个月", "app_context": "小米运动 / 日历", "task_type": "日程创建", "difficulty": "中等", "expected_steps": 6, "success_criteria": "批量创建重复健身日程"},
    {"task_id": "T019", "task_name": "同步会议到日历", "user_intent": "把邮件里的会议邀请加到日历", "app_context": "小米邮件 / 日历", "task_type": "日程创建", "difficulty": "困难", "expected_steps": 8, "success_criteria": "解析邮件并写入日历事件"},
    {"task_id": "T020", "task_name": "设置服药提醒", "user_intent": "每天早晚8点提醒吃维生素", "app_context": "时钟 / 健康", "task_type": "日程创建", "difficulty": "中等", "expected_steps": 5, "success_criteria": "创建每日两次闹钟或健康提醒"},
    # 内容发送 x5
    {"task_id": "T021", "task_name": "微信发送位置", "user_intent": "微信发给张三我现在的位置", "app_context": "微信", "task_type": "内容发送", "difficulty": "中等", "expected_steps": 5, "success_criteria": "在指定聊天发送实时位置"},
    {"task_id": "T022", "task_name": "邮件发送附件", "user_intent": "用QQ邮箱把这份PDF发给老板", "app_context": "QQ邮箱", "task_type": "内容发送", "difficulty": "困难", "expected_steps": 8, "success_criteria": "邮件发送成功含附件"},
    {"task_id": "T023", "task_name": "微博发布动态", "user_intent": "发微博说今天产品发布会很棒", "app_context": "微博", "task_type": "内容发送", "difficulty": "中等", "expected_steps": 6, "success_criteria": "动态发布成功可见"},
    {"task_id": "T024", "task_name": "短信发送验证码", "user_intent": "给10086发短信查话费", "app_context": "短信", "task_type": "内容发送", "difficulty": "简单", "expected_steps": 3, "success_criteria": "短信已发送"},
    {"task_id": "T025", "task_name": "飞书发送文档链接", "user_intent": "飞书群里分享产品PRD链接", "app_context": "飞书", "task_type": "内容发送", "difficulty": "中等", "expected_steps": 5, "success_criteria": "群内可见分享链接"},
    # 路线规划 x5
    {"task_id": "T026", "task_name": "公交路线去中关村", "user_intent": "从西二旗坐公交去中关村软件园", "app_context": "百度地图 / 高德", "task_type": "路线规划", "difficulty": "中等", "expected_steps": 6, "success_criteria": "展示公交换乘方案"},
    {"task_id": "T027", "task_name": "驾车导航回家", "user_intent": "开车导航回望京家园", "app_context": "高德地图", "task_type": "路线规划", "difficulty": "简单", "expected_steps": 4, "success_criteria": "启动驾车导航"},
    {"task_id": "T028", "task_name": "地铁换乘查询", "user_intent": "国贸到大兴机场怎么坐地铁", "app_context": "地铁App / 地图", "task_type": "路线规划", "difficulty": "中等", "expected_steps": 5, "success_criteria": "给出地铁换乘路线与时长"},
    {"task_id": "T029", "task_name": "骑行路线规划", "user_intent": "规划5公里骑行路线去奥林匹克公园", "app_context": "高德 / 小米运动", "task_type": "路线规划", "difficulty": "中等", "expected_steps": 5, "success_criteria": "展示骑行路线"},
    {"task_id": "T030", "task_name": "多目的地路线", "user_intent": "先去银行再去超市最后回家最优路线", "app_context": "地图", "task_type": "路线规划", "difficulty": "困难", "expected_steps": 9, "success_criteria": "生成包含多途经点的路线"},
    # 设置调整 x5
    {"task_id": "T031", "task_name": "开启深色模式", "user_intent": "把手机调成深色模式", "app_context": "系统设置", "task_type": "设置调整", "difficulty": "简单", "expected_steps": 3, "success_criteria": "深色模式已开启"},
    {"task_id": "T032", "task_name": "连接WiFi", "user_intent": "连接家里的WiFi密码12345678", "app_context": "WLAN 设置", "task_type": "设置调整", "difficulty": "中等", "expected_steps": 5, "success_criteria": "成功连接指定网络"},
    {"task_id": "T033", "task_name": "调整字体大小", "user_intent": "把系统字体调到最大", "app_context": "显示设置", "task_type": "设置调整", "difficulty": "简单", "expected_steps": 4, "success_criteria": "字体档位已调至最大"},
    {"task_id": "T034", "task_name": "管理应用权限", "user_intent": "关闭淘宝的位置权限", "app_context": "隐私与安全", "task_type": "设置调整", "difficulty": "中等", "expected_steps": 6, "success_criteria": "淘宝位置权限已关闭"},
    {"task_id": "T035", "task_name": "开启省电模式", "user_intent": "电量低于20%自动开启省电", "app_context": "电池与性能", "task_type": "设置调整", "difficulty": "困难", "expected_steps": 7, "success_criteria": "省电策略已配置"},
    # 额外 5 条覆盖边界
    {"task_id": "T036", "task_name": "小爱查股票", "user_intent": "小米股票今天涨了多少", "app_context": "小爱同学", "task_type": "信息查询", "difficulty": "简单", "expected_steps": 2, "success_criteria": "播报或展示股价涨跌"},
    {"task_id": "T037", "task_name": "饿了么搜奶茶", "user_intent": "饿了么找喜茶多肉葡萄", "app_context": "饿了么", "task_type": "App 内搜索", "difficulty": "简单", "expected_steps": 4, "success_criteria": "展示对应商品可下单"},
    {"task_id": "T038", "task_name": "话费充值", "user_intent": "支付宝给本机充100元话费", "app_context": "支付宝", "task_type": "生活服务", "difficulty": "中等", "expected_steps": 6, "success_criteria": "充值成功"},
    {"task_id": "T039", "task_name": "钉钉发送会议纪要", "user_intent": "钉钉项目群发今天会议纪要", "app_context": "钉钉", "task_type": "内容发送", "difficulty": "中等", "expected_steps": 6, "success_criteria": "消息发送成功"},
    {"task_id": "T040", "task_name": "关闭蓝牙", "user_intent": "关掉蓝牙节省电量", "app_context": "系统设置", "task_type": "设置调整", "difficulty": "简单", "expected_steps": 3, "success_criteria": "蓝牙已关闭"},
    # 异常处理类
    {"task_id": "T041", "task_name": "断网重试查天气", "user_intent": "网络恢复后帮我重新查明天北京天气", "app_context": "系统天气", "task_type": "信息查询", "difficulty": "中等", "expected_steps": 5, "success_criteria": "断网提示后重试并成功返回天气"},
    {"task_id": "T042", "task_name": "权限弹窗后完成缴费", "user_intent": "支付宝缴电费时允许必要权限并完成支付", "app_context": "支付宝", "task_type": "生活服务", "difficulty": "困难", "expected_steps": 9, "success_criteria": "处理权限弹窗后缴费成功"},
    {"task_id": "T043", "task_name": "登录过期后重发消息", "user_intent": "微信登录失效后重新登录并发送位置给张三", "app_context": "微信", "task_type": "内容发送", "difficulty": "困难", "expected_steps": 8, "success_criteria": "登录恢复后消息发送成功"},
]


def enrich_tasks(tasks: list) -> list:
    out = []
    for t in tasks:
        task = dict(t)
        if task["task_id"] in EXCEPTION_TASK_IDS:
            task["task_category"] = "异常处理类任务"
        else:
            task["task_category"] = TASK_TYPE_TO_CATEGORY.get(
                task["task_type"], "单 App 操作执行"
            )
        out.append(task)
    return out

AGENTS = [
    {
        "agent_id": "chatgpt_agent",
        "agent_name": "ChatGPT Agent",
        "agent_type": "通用 AI Agent",
        "display_name": "ChatGPT Agent",
        "description": "强意图理解与工具编排，移动端深度适配相对薄弱",
        "base_success_rate": 0.68,
        "avg_step_noise": 1,
        "strengths": ["复杂意图拆解", "多工具协同", "英文场景"],
        "weaknesses": ["移动端控件树", "国内 App 生态"],
        "error_weights": {"Intent Misunderstanding": 0.6, "UI Element Misclick": 1.5, "Wrong App Selection": 1.2},
    },
    {
        "agent_id": "manus",
        "agent_name": "Manus",
        "agent_type": "通用 AI Agent",
        "display_name": "Manus",
        "description": "长链路任务稳定性突出，适合自动化工作流",
        "base_success_rate": 0.72,
        "avg_step_noise": 0,
        "strengths": ["多步任务", "工具调用", "任务闭环"],
        "weaknesses": ["国内支付确认", "系统级设置"],
        "error_weights": {"Context Loss": 0.7, "Multi-step Planning Failure": 0.8},
    },
    {
        "agent_id": "doubao",
        "agent_name": "豆包",
        "agent_type": "中文 AI 助手",
        "display_name": "豆包",
        "description": "中文生活服务场景体验好，与字节系应用协同",
        "base_success_rate": 0.70,
        "avg_step_noise": 0,
        "strengths": ["中文理解", "生活服务", "内容消费"],
        "weaknesses": ["跨 App 导航", "系统深层设置"],
        "error_weights": {"Intent Misunderstanding": 0.7, "UI Element Misclick": 1.1},
    },
    {
        "agent_id": "xiaomi_uiagent",
        "agent_name": "小米 UIAgent Demo",
        "agent_type": "手机系统 UIAgent",
        "display_name": "小米 UIAgent Demo",
        "description": "面向 HyperOS 的智能操控假想方案，强调安全与移动适配",
        "base_success_rate": 0.78,
        "avg_step_noise": -1,
        "strengths": ["移动端适配", "安全确认", "系统能力打通"],
        "weaknesses": ["第三方 App 长尾", "复杂网页"],
        "error_weights": {"Confirmation Missing": 0.3, "UI Element Misclick": 0.8, "Missing Permission": 0.7},
    },
    {
        "agent_id": "claude_cu",
        "agent_name": "Claude Computer Use",
        "agent_type": "桌面 UI Agent",
        "display_name": "Claude Computer Use",
        "description": "UI 感知与推理能力强，桌面场景成熟",
        "base_success_rate": 0.66,
        "avg_step_noise": 1,
        "strengths": ["UI 定位", "屏幕理解", "谨慎决策"],
        "weaknesses": ["移动端生态", "国内 App"],
        "error_weights": {"UI Element Misclick": 0.6, "No Result Returned": 1.2},
    },
    {
        "agent_id": "baseline",
        "agent_name": "Baseline Agent",
        "agent_type": "规则基线 Agent",
        "display_name": "Baseline Agent",
        "description": "规则基线，用于对照实验与下限参考",
        "base_success_rate": 0.45,
        "avg_step_noise": 2,
        "strengths": ["可解释", "低成本"],
        "weaknesses": ["跨 App 导航", "系统深层设置", "复杂列表滚动"],
        "error_weights": {"Multi-step Planning Failure": 1.5, "UI Element Misclick": 1.4, "Context Loss": 1.3},
    },
]

def generate_records(tasks: list, agents: list, n: int = 125) -> pd.DataFrame:
    import random

    rng = random.Random(42)
    rows = []
    base_date = datetime(2025, 3, 1)
    for i in range(n):
        task = rng.choice(tasks)
        agent = rng.choice(agents)
        seed_extra = f"batch_{i}"
        ev = full_evaluation(task, agent, seed_extra)
        simulated_at = base_date + timedelta(
            days=rng.randint(0, 60),
            hours=rng.randint(8, 22),
            minutes=rng.randint(0, 59),
        )
        rows.append({
            "record_id": f"R{i+1:04d}",
            "task_id": task["task_id"],
            "agent_id": agent["agent_id"],
            "task_category": task["task_category"],
            "task_type": task["task_type"],
            "difficulty": task["difficulty"],
            "success": ev["success"],
            "completion_time": ev["duration_sec"],
            "step_count": ev["step_count"],
            "duration_sec": ev["duration_sec"],
            "error_type": ev["error_type"],
            "failure_reason": ev["failure_reason"],
            "simulated_at": simulated_at.strftime("%Y-%m-%d %H:%M:%S"),
            "intent_understanding_rate": ev["intent_understanding_rate"],
            "task_completion_rate": ev["task_completion_rate"],
            "step_accuracy": ev["step_accuracy"],
            "average_completion_time": ev["average_completion_time"],
            "user_confirmation_count": ev["user_confirmation_count"],
            "error_recovery_rate": ev["error_recovery_rate"],
            "cross_app_success_rate": ev["cross_app_success_rate"],
            "safety_risk_rate": ev["safety_risk_rate"],
        })
    return pd.DataFrame(rows)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tasks = enrich_tasks(TASKS)
    with open(DATA_DIR / "tasks.json", "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
    with open(DATA_DIR / "agents.json", "w", encoding="utf-8") as f:
        json.dump(AGENTS, f, ensure_ascii=False, indent=2)
    df = generate_records(tasks, AGENTS, 125)
    df.to_csv(DATA_DIR / "evaluation_records.csv", index=False, encoding="utf-8")
    cats = {t["task_category"] for t in tasks}
    print(f"Generated: {len(tasks)} tasks, {len(AGENTS)} agents, {len(df)} records, {len(cats)} categories")


if __name__ == "__main__":
    main()
