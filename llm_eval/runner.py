"""
模型调用 + 批量评测
"""

import os
import json
import time
import asyncio
import httpx


def load_testset(path):
    """加载 JSONL 测试集"""
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def resolve_api_key(key):
    """解析环境变量"""
    if key.startswith("${") and key.endswith("}"):
        return os.environ.get(key[2:-1], "")
    return key


async def call_model(client, base_url, api_key, model, question, timeout=30):
    """调用单个模型"""
    t0 = time.time()
    try:
        resp = await client.post(
            f"{base_url}/chat/completions",
            json={"model": model, "messages": [{"role": "user", "content": question}], "temperature": 0},
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        answer = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        latency_ms = (time.time() - t0) * 1000
        return {
            "answer": answer,
            "latency_ms": round(latency_ms, 1),
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "error": None,
        }
    except Exception as e:
        return {"answer": "", "latency_ms": 0, "prompt_tokens": 0, "completion_tokens": 0, "error": str(e)}


async def run_model(config, testset, scorer_func, concurrency=5):
    """评测单个模型"""
    api_key = resolve_api_key(config["api_key"])
    semaphore = asyncio.Semaphore(concurrency)

    async def process_one(client, item):
        async with semaphore:
            result = await call_model(client, config["base_url"], api_key, config["model"],
                                      item["question"])
            if result["error"]:
                score = 0.0
            else:
                score = scorer_func(item["answer"], result["answer"]) if scorer_func else 0.0
            return {"question": item["question"], "expected": item["answer"],
                    "actual": result["answer"], "score": score, "latency_ms": result["latency_ms"],
                    "tokens": result["prompt_tokens"] + result["completion_tokens"],
                    "error": result["error"]}

    async with httpx.AsyncClient() as client:
        tasks = [process_one(client, item) for item in testset]
        results = await asyncio.gather(*tasks)

    # 汇总
    valid = [r for r in results if r["error"] is None]
    return {
        "model": config["name"],
        "total": len(results),
        "errors": len(results) - len(valid),
        "avg_score": round(sum(r["score"] for r in valid) / len(valid), 4) if valid else 0,
        "avg_latency_ms": round(sum(r["latency_ms"] for r in valid) / len(valid), 1) if valid else 0,
        "total_tokens": sum(r["tokens"] for r in valid),
        "details": results,
    }


async def run_all(configs, testset, scorer_func, concurrency=5):
    """评测所有模型"""
    all_results = []
    for cfg in configs:
        result = await run_model(cfg, testset, scorer_func, concurrency)
        all_results.append(result)
    return all_results
