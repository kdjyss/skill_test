#!/usr/bin/env python3
"""
文档助手 — 单文件 Python 脚本

通过 OpenAI 兼容 API 调用模型，提供文档处理多功能能力：
  - summary   文档摘要（short/medium/detail）
  - qa        文档问答
  - mindmap   生成 Markdown 脑图
  - convert   格式转化（md/txt/json/yaml/csv）
  - polish    润色改写（formal/casual/academic/concise）

配置方式（环境变量）：
  OPENAI_BASE_URL  API 端点（默认 https://api.openai.com/v1）
  OPENAI_API_KEY   API 密钥（必填）
  OPENAI_MODEL     模型名称（默认 gpt-4o）

用法：
  python doc.py summary input.md
  python doc.py summary input.md --length detail -o summary.md
  python doc.py qa input.md --question "主要观点是什么？"
  python doc.py mindmap input.md --depth 4 -o mindmap.md
  python doc.py convert data.json --to yaml -o data.yaml
  python doc.py convert data.csv --to md -o table.md
  python doc.py polish draft.md --style academic -o polished.md
"""

import argparse
import csv
import io
import json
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

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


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
# 支持的文件格式
# ============================================================================

SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".yaml", ".yml", ".log"}


def detect_file_type(filepath: str) -> str:
    """根据扩展名检测文件类型，返回规范化类型名"""
    ext = Path(filepath).suffix.lower()
    ext_map = {
        ".txt": "txt",
        ".md": "md",
        ".csv": "csv",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".log": "log",
    }
    file_type = ext_map.get(ext)
    if file_type is None:
        print(f"警告：不支持的文件格式 '{ext}'，将按纯文本处理。", file=sys.stderr)
        return "txt"
    return file_type


# ============================================================================
# Prompt 常量
# ============================================================================

SYSTEM_BASE = """你是一个专业的文档处理助手。你的任务是根据用户需求对文档进行处理。

处理原则：
- 忠实于原文内容，不添加原文没有的信息
- 保持专业术语的准确性
- 输出使用 Markdown 格式
"""

SUMMARY_PROMPT = SYSTEM_BASE + """
你的任务是对文档进行摘要。

摘要长度要求：{length_desc}

输出格式：

## 文档摘要

> **文件：** {filename}  |  **字数：** {char_count}  |  **类型：** {file_type}

### 概述
（一句话概述文档核心内容）

### 关键要点
- 要点1
- 要点2
- ...（按重要性排序，3-7条）

{detail_section}

摘要原则：
- 按重要性排序要点
- 保留关键数据、结论、建议
- 去除冗余和重复表述
- 使用{lang}输出"""

QA_PROMPT = SYSTEM_BASE + """
你的任务是根据给定文档回答用户的问题。

规则：
- 答案必须基于文档内容，不要使用外部知识
- 如果文档中没有相关信息，明确说明"文档中未提及相关内容"
- 引用原文时使用引用格式（> ）标注出处
- 回答结构清晰，必要时使用列表
- 多个相关段落时，综合归纳后回答
- 使用{lang}输出

输出格式：

## 回答

（回答内容）

### 相关原文
> （引用的原文片段）"""

MINDMAP_PROMPT = SYSTEM_BASE + """
你的任务是将文档内容转化为层次化的思维导图（Markdown 缩进列表格式）。

规则：
- 使用 Markdown 无序列表表示层级关系（- 一级，  - 二级，    - 三级）
- 顶层节点为文档主题
- 最大层级深度：{depth} 层
- 每个节点简洁（10字以内为佳），用短语而非完整句子
- 同级节点数量控制在 3-7 个
- 覆盖文档的核心内容，忽略次要细节
- 使用{lang}输出

直接输出思维导图，不要添加额外说明。"""

CONVERT_PROMPT = SYSTEM_BASE + """
你的任务是将以下 {src_format} 格式的内容转换为 {tgt_format} 格式。

规则：
- 保留所有信息，不增不减
- 遵循目标格式的标准规范
- 保持内容的逻辑结构
- 直接输出转换结果，不要添加说明文字"""

POLISH_PROMPT = SYSTEM_BASE + """
你的任务是对文档进行润色改写，提升文字质量。

目标风格：{style_name}（{style_desc}）

润色原则：
- 保留原文的核心信息和意图
- 修正语法和标点错误
- 优化句式和段落结构
- 统一用词风格
- 不改变原文的事实性内容
{structure_hint}
- 使用{lang}输出

直接输出润色后的全文，不要添加额外说明。"""


# ============================================================================
# 本地格式转换器
# ============================================================================

def convert_json_to_yaml(text: str) -> str:
    """JSON → YAML（本地转换）"""
    if not HAS_YAML:
        print("错误：需要安装 pyyaml 库。请运行：pip install pyyaml", file=sys.stderr)
        sys.exit(1)
    data = json.loads(text)
    return yaml.dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False)


def convert_yaml_to_json(text: str) -> str:
    """YAML → JSON（本地转换）"""
    if not HAS_YAML:
        print("错误：需要安装 pyyaml 库。请运行：pip install pyyaml", file=sys.stderr)
        sys.exit(1)
    data = yaml.safe_load(text)
    return json.dumps(data, ensure_ascii=False, indent=2)


def convert_csv_to_md_table(text: str) -> str:
    """CSV → Markdown 表格（本地转换）"""
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return ""

    header = rows[0]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows[1:]:
        # 补齐列数
        while len(row) < len(header):
            row.append("")
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)


def convert_csv_to_txt(text: str) -> str:
    """CSV → 纯文本（本地转换）"""
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return ""

    lines = []
    header = rows[0]
    for row in rows[1:]:
        parts = []
        for i, val in enumerate(row):
            col_name = header[i] if i < len(header) else f"列{i+1}"
            parts.append(f"{col_name}: {val}")
        lines.append("; ".join(parts))

    return "\n".join(lines)


def convert_md_to_txt(text: str) -> str:
    """Markdown → 纯文本（本地转换，去除 Markdown 标记）"""
    result = text
    # 去除标题标记
    result = re.sub(r'^#{1,6}\s+', '', result, flags=re.MULTILINE)
    # 去除粗体/斜体
    result = re.sub(r'\*\*(.+?)\*\*', r'\1', result)
    result = re.sub(r'\*(.+?)\*', r'\1', result)
    result = re.sub(r'__(.+?)__', r'\1', result)
    result = re.sub(r'_(.+?)_', r'\1', result)
    # 去除行内代码
    result = re.sub(r'`(.+?)`', r'\1', result)
    # 去除链接，保留文本
    result = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', result)
    # 去除图片
    result = re.sub(r'!\[.*?\]\(.+?\)', '', result)
    # 去除引用标记
    result = re.sub(r'^>\s?', '', result, flags=re.MULTILINE)
    # 去除水平线
    result = re.sub(r'^[-*_]{3,}\s*$', '', result, flags=re.MULTILINE)
    # 去除列表标记前缀
    result = re.sub(r'^(\s*)[-*+]\s+', r'\1', result, flags=re.MULTILINE)
    result = re.sub(r'^(\s*)\d+\.\s+', r'\1', result, flags=re.MULTILINE)
    return result.strip()


# 本地转换路由表：(源格式, 目标格式) → 转换函数
LOCAL_CONVERTERS = {
    ("json", "yaml"): convert_json_to_yaml,
    ("yaml", "json"): convert_yaml_to_json,
    ("csv", "md"): convert_csv_to_md_table,
    ("csv", "txt"): convert_csv_to_txt,
    ("md", "txt"): convert_md_to_txt,
}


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
                print("错误：输入内容超过模型上下文长度。请尝试缩短输入文档。",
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
# 辅助函数
# ============================================================================

def _read_input(filepath: str) -> str:
    """读取输入文件"""
    p = Path(filepath)
    if not p.exists():
        print(f"错误：文件不存在 — {filepath}", file=sys.stderr)
        sys.exit(1)
    if p.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print(f"警告：不支持的文件格式 '{p.suffix}'，将按纯文本处理。", file=sys.stderr)
    content = p.read_text(encoding="utf-8").strip()
    if not content:
        print(f"错误：文件为空 — {filepath}", file=sys.stderr)
        sys.exit(1)
    return content


def _write_output(content: str, output_path: Optional[str]) -> None:
    """输出结果到 stdout 或文件"""
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
        print(f"已保存到 {output_path}", file=sys.stderr)
    else:
        print(content)


def _resolve_lang(lang: str) -> str:
    """解析语言参数，返回提示词用的语言描述"""
    lang_map = {
        "zh": "中文",
        "en": "English",
        "auto": "与原文相同的语言",
    }
    return lang_map.get(lang, "中文")


# ============================================================================
# 子命令实现
# ============================================================================

def cmd_summary(args: argparse.Namespace) -> str:
    """文档摘要"""
    content = _read_input(args.input_file)
    config = load_config(args)
    file_type = detect_file_type(args.input_file)
    filename = Path(args.input_file).name
    char_count = len(content)
    lang = _resolve_lang(args.lang)

    length_desc_map = {
        "short": "简短摘要 — 一段话概述（50-100字），只保留最核心的信息",
        "medium": "中等摘要 — 结构化要点列表（3-7条），覆盖主要信息",
        "detail": "详细摘要 — 分段详细摘要，包含章节标题和子要点，尽量全面",
    }
    detail_section = ""
    if args.length == "detail":
        detail_section = "### 详细摘要\n（按文档结构分段展开，每段包含标题和要点）"

    system_prompt = SUMMARY_PROMPT.format(
        length_desc=length_desc_map[args.length],
        filename=filename,
        char_count=char_count,
        file_type=file_type,
        detail_section=detail_section,
        lang=lang,
    )

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, content)


def cmd_qa(args: argparse.Namespace) -> str:
    """文档问答"""
    content = _read_input(args.input_file)
    config = load_config(args)
    lang = _resolve_lang(args.lang)

    system_prompt = QA_PROMPT.format(lang=lang)
    user_content = f"文档内容：\n\n{content}\n\n问题：{args.question}"

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, user_content)


def cmd_mindmap(args: argparse.Namespace) -> str:
    """生成脑图"""
    content = _read_input(args.input_file)
    config = load_config(args)
    lang = _resolve_lang(args.lang)

    system_prompt = MINDMAP_PROMPT.format(depth=args.depth, lang=lang)

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, content)


def cmd_convert(args: argparse.Namespace) -> str:
    """格式转化"""
    content = _read_input(args.input_file)
    src_format = detect_file_type(args.input_file)
    tgt_format = args.to

    if src_format == tgt_format:
        print("提示：源格式与目标格式相同，无需转换。", file=sys.stderr)
        return content

    # 尝试本地转换
    converter = LOCAL_CONVERTERS.get((src_format, tgt_format))
    if converter:
        try:
            print(f"使用本地转换：{src_format} → {tgt_format}", file=sys.stderr)
            return converter(content)
        except (json.JSONDecodeError, csv.Error) as e:
            print(f"本地转换失败（{e}），改用 LLM 转换...", file=sys.stderr)
        except Exception as e:
            print(f"本地转换失败（{e}），改用 LLM 转换...", file=sys.stderr)

    # LLM 转换
    config = load_config(args)
    format_names = {
        "txt": "纯文本", "md": "Markdown", "json": "JSON",
        "yaml": "YAML", "csv": "CSV", "log": "日志文本",
    }
    system_prompt = CONVERT_PROMPT.format(
        src_format=format_names.get(src_format, src_format),
        tgt_format=format_names.get(tgt_format, tgt_format),
    )

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, content)


def cmd_polish(args: argparse.Namespace) -> str:
    """润色改写"""
    content = _read_input(args.input_file)
    config = load_config(args)
    lang = _resolve_lang(args.lang)

    style_info = {
        "formal": ("正式", "书面语，结构严谨，用词准确"),
        "casual": ("轻松", "口语化，亲切自然，易于理解"),
        "academic": ("学术", "学术规范，逻辑严密，用词专业"),
        "concise": ("精简", "去除冗余，精炼表达，保留核心信息"),
    }
    style_name, style_desc = style_info[args.style]

    structure_hint = ""
    if args.preserve_structure:
        structure_hint = "- 保持原文的标题层级和段落结构不变"

    system_prompt = POLISH_PROMPT.format(
        style_name=style_name,
        style_desc=style_desc,
        structure_hint=structure_hint,
        lang=lang,
    )

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, content)


# ============================================================================
# argparse 入口
# ============================================================================

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="文档助手 — 通过 OpenAI 兼容 API 处理文档",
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

    # summary
    p_sum = subparsers.add_parser("summary", help="文档摘要")
    p_sum.add_argument("input_file", help="输入文件路径")
    p_sum.add_argument("--length", choices=["short", "medium", "detail"],
                       default="medium", help="摘要长度 (默认: medium)")
    p_sum.add_argument("--lang", choices=["zh", "en", "auto"],
                       default="auto", help="输出语言 (默认: auto)")

    # qa
    p_qa = subparsers.add_parser("qa", help="文档问答")
    p_qa.add_argument("input_file", help="输入文件路径")
    p_qa.add_argument("--question", "-q", required=True,
                      help="要提问的问题")
    p_qa.add_argument("--lang", choices=["zh", "en", "auto"],
                      default="auto", help="输出语言 (默认: auto)")

    # mindmap
    p_mind = subparsers.add_parser("mindmap", help="生成 Markdown 脑图")
    p_mind.add_argument("input_file", help="输入文件路径")
    p_mind.add_argument("--depth", type=int, choices=[2, 3, 4],
                        default=3, help="层级深度 (默认: 3)")
    p_mind.add_argument("--lang", choices=["zh", "en", "auto"],
                        default="auto", help="输出语言 (默认: auto)")

    # convert
    p_conv = subparsers.add_parser("convert", help="格式转化")
    p_conv.add_argument("input_file", help="输入文件路径")
    p_conv.add_argument("--to", required=True,
                        choices=["md", "txt", "json", "yaml", "csv"],
                        help="目标格式")

    # polish
    p_pol = subparsers.add_parser("polish", help="润色改写")
    p_pol.add_argument("input_file", help="输入文件路径")
    p_pol.add_argument("--style", choices=["formal", "casual", "academic", "concise"],
                       default="formal", help="目标风格 (默认: formal)")
    p_pol.add_argument("--preserve-structure", action="store_true",
                       help="保持原文标题和段落结构不变")
    p_pol.add_argument("--lang", choices=["zh", "en", "auto"],
                       default="auto", help="输出语言 (默认: auto)")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    cmd_map = {
        "summary": cmd_summary,
        "qa": cmd_qa,
        "mindmap": cmd_mindmap,
        "convert": cmd_convert,
        "polish": cmd_polish,
    }

    handler = cmd_map[args.command]
    result = handler(args)
    _write_output(result, args.output)


if __name__ == "__main__":
    main()
