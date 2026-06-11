"""
LLM Eval — CLI 入口
"""

import os
import sys
import json
import asyncio
import argparse
from datetime import datetime

import yaml

from .runner import load_testset, run_all
from .scorer import exact_score, semantic_score, LLMScorer
from .reporter import print_results, print_details, generate_markdown

import httpx


def main():
    parser = argparse.ArgumentParser(description="LLM Eval — 大模型评测工具")
    parser.add_argument("command", choices=["run", "list"], help="run=评测, list=列出测试集")
    parser.add_argument("--config", default="config.yaml", help="配置文件")
    parser.add_argument("--testset", default=None, help="测试集路径")
    parser.add_argument("--scorer", choices=["exact", "semantic", "llm"], default=None, help="评分方式")
    parser.add_argument("--output", default=None, help="输出 Markdown 报告路径")
    parser.add_argument("--details", action="store_true", help="输出每题详情")
    args = parser.parse_args()

    if args.command == "list":
        testset_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "testsets")
        if not os.path.isdir(testset_dir):
            testset_dir = "testsets"
        for f in sorted(os.listdir(testset_dir)):
            if f.endswith(".jsonl"):
                path = os.path.join(testset_dir, f)
                count = sum(1 for _ in open(path))
                print(f"  {f:<20} ({count} 题)")
        return

    # 加载配置
    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    # 测试集
    testset_path = args.testset
    if not testset_path:
        testset_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "testsets")
        if not os.path.isdir(testset_dir):
            testset_dir = "testsets"
        testset_path = os.path.join(testset_dir, "general.jsonl")

    testset = load_testset(testset_path)
    print(f"📋 测试集: {testset_path} ({len(testset)} 题)")

    # 评分方式
    scorer_name = args.scorer or config.get("scorer", "exact")
    if scorer_name == "exact":
        scorer_func = lambda a, e: exact_score(a, e)
    elif scorer_name == "semantic":
        scorer_func = lambda a, e: semantic_score(a, e)
    elif scorer_name == "llm":
        judge = config.get("judge_model", {})
        api_key = judge.get("api_key", "")
        if api_key.startswith("${") and api_key.endswith("}"):
            api_key = os.environ.get(api_key[2:-1], "")
        client = httpx.AsyncClient(base_url=judge["base_url"], api_key=api_key)
        llm_scorer = LLMScorer(client, judge["model"])
        scorer_func = lambda a, e: None  # LLM scorer 需要 question，单独处理
    else:
        scorer_func = lambda a, e: exact_score(a, e)

    print(f"🎯 评分方式: {scorer_name}")
    print(f"🤖 模型: {', '.join(m['name'] for m in config['models'])}")
    print()

    # 运行
    results = asyncio.run(run_all(config["models"], testset, scorer_func,
                                   config.get("concurrency", 5)))

    # 输出
    print_results(results)
    if args.details:
        print_details(results)

    # 保存报告
    if args.output:
        md = generate_markdown(results, testset_path)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"\n📄 报告已保存: {args.output}")


if __name__ == "__main__":
    main()
