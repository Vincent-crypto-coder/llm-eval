<p align="center">
  <img src="https://img.shields.io/badge/LLM-Eval-blue?style=for-the-badge&logo=openai" alt="LLM Eval">
  <img src="https://img.shields.io/badge/Python-3.10+-yellow?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/评测-自动化-green?style=for-the-badge" alt="Auto Eval">
  <img src="https://img.shields.io/github/stars/Vincent-crypto-coder/llm-eval?style=for-the-badge&logo=github" alt="Stars">
</p>

<h1 align="center">📊 LLM Eval</h1>

<p align="center">
  <b>一条命令，评测多个大模型的准确率、速度、花费</b><br>
  <sub>内置中文测试集，支持自定义数据，输出 Markdown 对比报告</sub>
</p>

---

## 🤔 Why?

你用 DeepSeek 还是通义千问？GPT-4o 值不值那个价？

**别靠感觉，靠数据。**

LLM Eval 帮你用同一批题目测多个模型，自动评分，输出对比报告。

```bash
# 一条命令搞定
llm-eval run --config config.yaml --testset testsets/chinese.jsonl --output report.md
```

输出：

```
┌──────────────┬────────┬──────────┬───────────┬────────┐
│ 模型         │ 准确率 │ 平均延迟 │ 总 Tokens │ 错误数 │
├──────────────┼────────┼──────────┼───────────┼────────┤
│ qwen-turbo   │ 93.3%  │ 680ms   │ 1250      │ 0      │
│ deepseek-chat│ 86.7%  │ 950ms   │ 1580      │ 0      │
│ gpt-4o       │ 100%   │ 2100ms  │ 1100      │ 0      │
└──────────────┴────────┴──────────┴───────────┴────────┘
```

## 🚀 Quick Start

```bash
git clone https://github.com/Vincent-crypto-coder/llm-eval.git
cd llm-eval
pip install -r requirements.txt

# 配置 API Key
export DASHSCOPE_API_KEY=sk-xxx
export DEEPSEEK_API_KEY=sk-xxx

# 运行评测
python -m llm_eval run --testset testsets/general.jsonl --details
```

## 📋 内置测试集

| 测试集 | 题数 | 说明 |
|--------|------|------|
| `general.jsonl` | 15 | 通用常识问答 |
| `coding.jsonl` | 10 | 编程知识 |
| `chinese.jsonl` | 10 | 中文理解（成语、古诗、文学） |

## 🎯 3 种评分方式

| 方式 | 说明 | 适用场景 |
|------|------|----------|
| `exact` | 精确匹配（包含也算对） | 答案明确的题 |
| `semantic` | 词重叠相似度 | 答案可能有多种表述 |
| `llm` | GPT-4o 当裁判打分 | 开放性问题 |

```bash
# 使用 LLM 裁判
python -m llm_eval run --scorer llm --testset testsets/chinese.jsonl
```

## 📝 自定义测试集

创建 JSONL 文件，每行一个问题：

```jsonl
{"question": "你的问题", "expected": "标准答案", "category": "分类"}
```

## 📊 输出报告

```bash
python -m llm_eval run --testset testsets/general.jsonl --output report.md
```

生成 Markdown 格式的评测报告，可直接贴到 README 或发给老板。

## 🔗 搭配 LLM Gateway 使用

如果你有 [LLM Gateway](https://github.com/Vincent-crypto-coder/llm-gateway)，可以一次测所有 Provider：

```yaml
models:
  - name: via-gateway
    base_url: http://localhost:8000/v1
    api_key: any
    model: deepseek-chat
```

## 📄 License

[MIT](LICENSE)
