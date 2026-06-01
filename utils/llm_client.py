"""OpenAI-compatible API 预留（默认不启用）。"""
import os

import pandas as pd

from utils.config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL


def summarize_report(base_summary: str, df: pd.DataFrame) -> str | None:
    """使用 LLM 润色产品分析总结。"""
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
        stats = (
            f"记录数={len(df)}, 成功率={df['success'].mean():.2%}"
            if not df.empty
            else "无数据"
        )
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是手机 UIAgent 产品分析师，用简洁中文润色以下评测总结，保持数据准确，150-250字。",
                },
                {
                    "role": "user",
                    "content": f"统计：{stats}\n\n初稿：{base_summary}",
                },
            ],
            max_tokens=400,
        )
        return resp.choices[0].message.content
    except Exception:
        return None
