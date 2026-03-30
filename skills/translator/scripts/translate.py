#!/usr/bin/env python3
"""
翻译助手 — 单文件 Python 脚本

通过 OpenAI 兼容 API 调用模型，提供中英互译对照翻译能力：
  - text    翻译文本片段（参数或 stdin）
  - file    翻译文件

配置方式（环境变量）：
  OPENAI_BASE_URL  API 端点（默认 https://api.openai.com/v1）
  OPENAI_API_KEY   API 密钥（必填）
  OPENAI_MODEL     模型名称（默认 gpt-4o）

用法：
  python translate.py text "Hello, world!"
  python translate.py text "你好，世界！"
  echo "Hello world" | python translate.py text -
  python translate.py file input.txt --mode sentence -o output.md
"""

import argparse
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    from openai import OpenAI, APIError, APIConnectionError, RateLimitError
except ImportError:
    print("错误：需要安装 openai 库。请运行：pip install openai", file=sys.stderr)
    sys.exit(1)


# ============================================================================
# 配置
# ============================================================================

@dataclass
class Config:
    base_url: str = "https://api.openai.com/v1"
    api_key: str = ""
    model: str = "gpt-4o"


def load_config(args: argparse.Namespace) -> Config:
    """加载配置，优先级：CLI 参数 > 环境变量 > 默认值"""
    cfg = Config()
    cfg.base_url = args.base_url or os.getenv("OPENAI_BASE_URL", cfg.base_url)
    cfg.api_key = args.api_key or os.getenv("OPENAI_API_KEY", "")
    cfg.model = args.model or os.getenv("OPENAI_MODEL", cfg.model)
    if not cfg.api_key:
        print("错误：未设置 API 密钥。请通过 --api-key 或 OPENAI_API_KEY 环境变量配置。",
              file=sys.stderr)
        sys.exit(1)
    return cfg


# ============================================================================
# 语言检测
# ============================================================================

RE_CHINESE = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf]')


def detect_direction(text: str) -> str:
    """检测翻译方向：zh2en 或 en2zh"""
    total_chars = len(text.strip())
    if total_chars == 0:
        return "en2zh"
    chinese_chars = len(RE_CHINESE.findall(text))
    ratio = chinese_chars / total_chars
    return "zh2en" if ratio > 0.3 else "en2zh"


def direction_label(direction: str) -> tuple[str, str]:
    """返回 (源语言名, 目标语言名)"""
    if direction == "zh2en":
        return ("中文", "英文")
    else:
        return ("英文", "中文")


# ============================================================================
# 文本分段
# ============================================================================

def split_paragraphs(text: str) -> list[str]:
    """按空行分段"""
    paragraphs = re.split(r'\n\s*\n', text.strip())
    return [p.strip() for p in paragraphs if p.strip()]


def split_sentences(text: str) -> list[str]:
    """按句子分割（支持中英文标点）"""
    # 先按段落分，再按句子分
    sentences = re.split(r'(?<=[。！？.!?])\s*', text.strip())
    return [s.strip() for s in sentences if s.strip()]


# ============================================================================
# Prompt 构建
# ============================================================================

SYSTEM_PARAGRAPH = """你是一个专业的{src}到{tgt}翻译专家。

翻译原则：
- 信达雅：准确传达原意，表达通顺自然，文风适当
- 术语一致性：同一术语全文统一翻译
- 专有名词（人名、品牌、技术术语）保留原文，必要时括号注释
- 保留原文的 Markdown 格式结构（标题、列表、代码块等）
- 不增不减：不添加原文没有的信息，不遗漏原文有的内容

你将收到若干段原文（用 ===PARAGRAPH=== 分隔）。请对每段翻译，输出格式为：

对于每一段，先输出原文（以 > 引用格式），然后空一行输出译文，段与段之间空一行。

示例输出格式：
> 原文第一段

译文第一段

> 原文第二段

译文第二段"""

SYSTEM_SENTENCE = """你是一个专业的{src}到{tgt}翻译专家。

翻译原则：
- 信达雅：准确传达原意，表达通顺自然，文风适当
- 术语一致性：同一术语全文统一翻译
- 专有名词保留原文，必要时括号注释
- 不增不减

你将收到若干句原文（每行一句）。请输出 Markdown 表格，两列分别为原文和译文。

输出格式：
| 原文 | 译文 |
|------|------|
| 原文句子1 | 译文句子1 |
| 原文句子2 | 译文句子2 |"""

SYSTEM_PLAIN = """你是一个专业的{src}到{tgt}翻译专家。

翻译原则：
- 信达雅：准确传达原意，表达通顺自然，文风适当
- 术语一致性：同一术语全文统一翻译
- 专有名词保留原文，必要时括号注释
- 保留原文的 Markdown 格式结构
- 不增不减

请直接输出翻译结果，不要包含原文，不要添加任何额外说明。"""


def build_prompt(text: str, direction: str, mode: str) -> tuple[str, str]:
    """构建 system prompt 和 user content，返回 (system, user)"""
    src, tgt = direction_label(direction)

    if mode == "paragraph":
        paragraphs = split_paragraphs(text)
        system = SYSTEM_PARAGRAPH.format(src=src, tgt=tgt)
        user = "\n===PARAGRAPH===\n".join(paragraphs)
    elif mode == "sentence":
        sentences = split_sentences(text)
        system = SYSTEM_SENTENCE.format(src=src, tgt=tgt)
        user = "\n".join(sentences)
    else:  # plain
        system = SYSTEM_PLAIN.format(src=src, tgt=tgt)
        user = text

    return system, user


# ============================================================================
# API 调用
# ============================================================================

def create_client(config: Config) -> OpenAI:
    return OpenAI(base_url=config.base_url, api_key=config.api_key)


def call_llm(client: OpenAI, model: str, system_prompt: str, user_content: str,
             max_retries: int = 3) -> str:
    """调用 LLM，带重试"""
    for attempt in range(max_retries):
        try:
            print(f"正在调用模型 {model}...", file=sys.stderr)
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content
        except RateLimitError:
            wait = 2 ** (attempt + 1)
            print(f"触发限流，{wait}秒后重试...", file=sys.stderr)
            time.sleep(wait)
        except APIConnectionError as e:
            if attempt < max_retries - 1:
                print(f"连接失败，重试中... ({e})", file=sys.stderr)
                time.sleep(2)
            else:
                print(f"错误：无法连接到 API ({client.base_url})。请检查 OPENAI_BASE_URL 配置。",
                      file=sys.stderr)
                sys.exit(1)
        except APIError as e:
            if "context_length" in str(e).lower():
                print("错误：输入内容超过模型上下文长度。请尝试缩短输入文本。",
                      file=sys.stderr)
                sys.exit(1)
            if attempt < max_retries - 1:
                print(f"API 错误，重试中... ({e})", file=sys.stderr)
                time.sleep(2)
            else:
                print(f"错误：API 调用失败 — {e}", file=sys.stderr)
                sys.exit(1)

    print("错误：重试次数耗尽。", file=sys.stderr)
    sys.exit(1)


# ============================================================================
# 长文本分块
# ============================================================================

MAX_CHUNK_CHARS = 3000  # 每块大约 3000 字符，留足 token 余量


def chunk_text(text: str, mode: str) -> list[str]:
    """将长文本分块，保持段落/句子完整性"""
    if len(text) <= MAX_CHUNK_CHARS:
        return [text]

    if mode == "sentence":
        units = split_sentences(text)
    else:
        units = split_paragraphs(text)

    chunks = []
    current_chunk = []
    current_len = 0

    for unit in units:
        unit_len = len(unit)
        if current_len + unit_len > MAX_CHUNK_CHARS and current_chunk:
            sep = "\n" if mode == "sentence" else "\n\n"
            chunks.append(sep.join(current_chunk))
            current_chunk = []
            current_len = 0
        current_chunk.append(unit)
        current_len += unit_len

    if current_chunk:
        sep = "\n" if mode == "sentence" else "\n\n"
        chunks.append(sep.join(current_chunk))

    return chunks


# ============================================================================
# 子命令实现
# ============================================================================

def cmd_text(args: argparse.Namespace) -> str:
    """翻译文本片段"""
    if args.content == "-":
        text = sys.stdin.read().strip()
    else:
        text = args.content

    if not text:
        print("错误：输入文本为空。", file=sys.stderr)
        sys.exit(1)

    config = load_config(args)
    direction = args.direction
    if direction == "auto":
        direction = detect_direction(text)
        src, tgt = direction_label(direction)
        print(f"检测到翻译方向：{src} → {tgt}", file=sys.stderr)

    mode = args.mode
    return _translate(text, direction, mode, config)


def cmd_file(args: argparse.Namespace) -> str:
    """翻译文件"""
    filepath = args.input_file
    p = Path(filepath)
    if not p.exists():
        print(f"错误：文件不存在 — {filepath}", file=sys.stderr)
        sys.exit(1)

    text = p.read_text(encoding="utf-8").strip()
    if not text:
        print(f"错误：文件为空 — {filepath}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args)
    direction = args.direction
    if direction == "auto":
        direction = detect_direction(text)
        src, tgt = direction_label(direction)
        print(f"检测到翻译方向：{src} → {tgt}", file=sys.stderr)

    mode = args.mode

    # SRT 文件特殊处理
    if p.suffix.lower() == ".srt":
        return _translate_srt(text, direction, config)

    return _translate(text, direction, mode, config)


def _translate(text: str, direction: str, mode: str, config: Config) -> str:
    """核心翻译逻辑，支持长文本分块"""
    client = create_client(config)
    chunks = chunk_text(text, mode)

    if len(chunks) == 1:
        system, user = build_prompt(text, direction, mode)
        return call_llm(client, config.model, system, user)

    # 多块翻译
    results = []
    for i, chunk in enumerate(chunks):
        print(f"翻译进度：{i + 1}/{len(chunks)}...", file=sys.stderr)
        system, user = build_prompt(chunk, direction, mode)
        result = call_llm(client, config.model, system, user)
        results.append(result)

    return "\n\n".join(results)


def _translate_srt(text: str, direction: str, config: Config) -> str:
    """翻译 SRT 字幕文件，保持时间轴格式"""
    src, tgt = direction_label(direction)
    system = f"""你是一个专业的{src}到{tgt}字幕翻译专家。

翻译原则：
- 准确传达原意，表达通顺自然
- 保持字幕简洁，适合屏幕显示
- 保留所有序号和时间轴（如 00:01:23,456 --> 00:01:25,789），仅翻译字幕文本
- 不增不减

请直接输出完整的翻译后的 SRT 内容。"""

    client = create_client(config)
    chunks = chunk_text(text, "paragraph")

    if len(chunks) == 1:
        return call_llm(client, config.model, system, text)

    results = []
    for i, chunk in enumerate(chunks):
        print(f"翻译进度：{i + 1}/{len(chunks)}...", file=sys.stderr)
        result = call_llm(client, config.model, system, chunk)
        results.append(result)

    return "\n\n".join(results)


# ============================================================================
# 输出
# ============================================================================

def _write_output(content: str, output_path: Optional[str]) -> None:
    """输出结果到 stdout 或文件"""
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
        print(f"已保存到 {output_path}", file=sys.stderr)
    else:
        print(content)


# ============================================================================
# argparse 入口
# ============================================================================

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="翻译助手 — 通过 OpenAI 兼容 API 进行中英互译",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # 通用参数
    parser.add_argument("--base-url", default=None,
                        help="API 端点 (默认: $OPENAI_BASE_URL 或 https://api.openai.com/v1)")
    parser.add_argument("--api-key", default=None,
                        help="API 密钥 (默认: $OPENAI_API_KEY)")
    parser.add_argument("--model", default=None,
                        help="模型名称 (默认: $OPENAI_MODEL 或 gpt-4o)")
    parser.add_argument("-o", "--output", default=None,
                        help="输出文件路径 (默认: stdout)")

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # text
    p_text = subparsers.add_parser("text", help="翻译文本片段")
    p_text.add_argument("content", help="要翻译的文本，使用 - 从 stdin 读取")
    p_text.add_argument("--mode", choices=["paragraph", "sentence", "plain"],
                        default="paragraph", help="翻译模式 (默认: paragraph)")
    p_text.add_argument("--direction", choices=["auto", "zh2en", "en2zh"],
                        default="auto", help="翻译方向 (默认: auto)")

    # file
    p_file = subparsers.add_parser("file", help="翻译文件")
    p_file.add_argument("input_file", help="输入文件路径")
    p_file.add_argument("--mode", choices=["paragraph", "sentence", "plain"],
                        default="paragraph", help="翻译模式 (默认: paragraph)")
    p_file.add_argument("--direction", choices=["auto", "zh2en", "en2zh"],
                        default="auto", help="翻译方向 (默认: auto)")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    cmd_map = {
        "text": cmd_text,
        "file": cmd_file,
    }

    handler = cmd_map[args.command]
    result = handler(args)
    _write_output(result, args.output)


if __name__ == "__main__":
    main()
