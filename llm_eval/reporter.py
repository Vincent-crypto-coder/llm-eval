"""
报告生成
"""

from rich.console import Console
from rich.table import Table


console = Console()


def print_results(results):
    """终端彩色输出"""
    table = Table(title="📊 LLM 评测结果", show_lines=True)
    table.add_column("模型", style="cyan", min_width=15)
    table.add_column("准确率", style="green", justify="center")
    table.add_column("平均延迟", style="yellow", justify="center")
    table.add_column("总 Tokens", justify="center")
    table.add_column("错误数", style="red", justify="center")
    table.add_column("总题数", justify="center")

    for r in results:
        acc = f"{r['avg_score']*100:.1f}%"
        latency = f"{r['avg_latency_ms']:.0f}ms"
        table.add_row(r["model"], acc, latency, str(r["total_tokens"]),
                      str(r["errors"]), str(r["total"]))

    console.print(table)


def print_details(results):
    """输出每道题的详情"""
    for r in results:
        console.print(f"\n[bold cyan]━━━ {r['model']} ━━━[/bold cyan]")
        for i, d in enumerate(r["details"]):
            status = "✅" if d["score"] >= 0.8 else "⚠️" if d["score"] >= 0.5 else "❌"
            console.print(f"  {status} Q: {d['question']}")
            if d["error"]:
                console.print(f"    [red]错误: {d['error']}[/red]")
            else:
                console.print(f"    期望: {d['expected']}")
                console.print(f"    实际: {d['actual'][:80]}")


def generate_markdown(results, testset_path):
    """生成 Markdown 报告"""
    lines = ["# 📊 LLM 评测报告\n"]
    lines.append(f"测试集: `{testset_path}`\n")
    lines.append("| 模型 | 准确率 | 平均延迟 | 总 Tokens | 错误数 |")
    lines.append("|------|--------|----------|-----------|--------|")

    for r in results:
        acc = f"{r['avg_score']*100:.1f}%"
        latency = f"{r['avg_latency_ms']:.0f}ms"
        lines.append(f"| {r['model']} | {acc} | {latency} | {r['total_tokens']} | {r['errors']} |")

    lines.append("\n## 详细结果\n")
    for r in results:
        lines.append(f"### {r['model']}\n")
        for d in r["details"]:
            status = "✅" if d["score"] >= 0.8 else "⚠️" if d["score"] >= 0.5 else "❌"
            lines.append(f"- {status} **Q**: {d['question']}")
            lines.append(f"  - 期望: {d['expected']}")
            lines.append(f"  - 实际: {d['actual'][:100]}")
        lines.append("")

    return "\n".join(lines)
