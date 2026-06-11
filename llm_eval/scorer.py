"""
评分模块
"""

import re
import numpy as np


def normalize(text):
    """标准化文本用于比较"""
    text = text.strip().lower()
    text = re.sub(r"[\s\n]+", "", text)
    text = re.sub(r"[，。！？、；：""''（）【】《》]", "", text)
    text = re.sub(r"[,.!?;:\"\'()\[\]<>]", "", text)
    return text


def exact_score(answer, expected):
    """精确匹配评分"""
    a = normalize(answer)
    e = normalize(expected)
    if a == e:
        return 1.0
    if e in a or a in e:
        return 0.8
    return 0.0


def semantic_score(answer, expected):
    """语义相似度评分（基于词重叠）"""
    a_words = set(normalize(answer))
    e_words = set(normalize(expected))
    if not e_words:
        return 0.0
    overlap = len(a_words & e_words)
    return min(overlap / len(e_words), 1.0)


class LLMScorer:
    """LLM 裁判评分"""

    def __init__(self, client, judge_model):
        self.client = client
        self.judge_model = judge_model

    async def score(self, question, answer, expected):
        prompt = f"""你是一个评测裁判。请根据标准答案，判断模型回答是否正确。

问题：{question}
标准答案：{expected}
模型回答：{answer}

评分标准：
- 完全正确（含义一致）：1.0
- 部分正确（核心信息对但不完整）：0.5
- 错误：0.0

只输出一个数字（1.0、0.5 或 0.0），不要输出其他内容。"""

        try:
            resp = await self.client.post(
                f"{self.client.base_url}/chat/completions",
                json={"model": self.judge_model, "messages": [{"role": "user", "content": prompt}], "temperature": 0},
                headers={"Authorization": f"Bearer {self.client.api_key}"}
            )
            content = resp.json()["choices"][0]["message"]["content"].strip()
            nums = re.findall(r"[01]\.?\d*", content)
            return float(nums[0]) if nums else 0.0
        except Exception:
            return exact_score(answer, expected)
