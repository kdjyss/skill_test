#!/usr/bin/env python3
"""
会议助手 — 单文件 Python 脚本

通过 OpenAI 兼容 API 调用三方模型，提供会议处理全流程能力：
  - summarize       完整会议纪要（时间片/全文/说话人三种模式）
  - extract-todos   提取待办事项
  - extract-decisions 提取关键决策
  - condense        全文凝练
  - preview         片段增量速览

配置方式（环境变量）：
  OPENAI_BASE_URL  API 端点（默认 https://api.openai.com/v1）
  OPENAI_API_KEY   API 密钥（必填）
  OPENAI_MODEL     模型名称（默认 gpt-4o）

用法：
  python meeting.py summarize input.md
  python meeting.py summarize --mode speaker input.md -o output.md
  python meeting.py extract-todos input.md
  python meeting.py extract-decisions input.md
  python meeting.py condense input.md
  python meeting.py preview segment.md --state-file state.json [--finalize]
"""

import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field, asdict
from enum import Enum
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
# Prompt 常量
# ============================================================================

SYSTEM_BASE = """你是一个专业的会议纪要助手。你的任务是将会议记录/转录整理为结构化的文档。

处理原则：
- 保留所有实质性信息（数据、决策、分工、时间节点）
- 去除寒暄、重复表述、无意义过渡语
- 将口语化表达转为书面语
- 修正明显的语音转录错误（同音字、断句）
- 保留原始语义，不添加原文没有的信息
- 输出使用 Markdown 格式
- 缺失的元信息留空，不要编造"""

OUTPUT_TEMPLATE = """
输出必须严格按以下模板组织：

# 会议纪要：{标题}

> **日期：** {日期}  |  **时长：** {时长}  |  **参会人：** {参会人列表}
> **纪要模式：** {模式名}  |  **记录人：** AI 助手

---

## 一句话总结

{20字以内的核心结论}

## 关键决策

{决策列表，按 已决定→待定→推翻 排序，每条包含背景、理由、影响}

## 摘要

{3-7条关键要点，按重要性排序}

## 详细内容

{按所选模式组织的完整内容}

## 待办事项

| 优先级 | 事项 | 负责人 | 截止日期 | 备注 |
|--------|------|--------|----------|------|
| P1 | ... | ... | ... | ... |

## 备注

{补充信息、遗留问题、下次会议安排等}
"""

SUMMARIZE_TIME_SLICE = SYSTEM_BASE + """

你的任务是按【时间片模式】生成会议纪要。

时间片模式规则：
- 按自然话题转换点切分时间片（而非机械等分）
- 每个时间片包含：时间范围、话题标题、核心要点（3-5条）、涉及人员
- 相邻时间片如果讨论同一话题，合并为一个片段

详细内容部分的格式示例：
### [00:00 - 00:12] 项目进度回顾
**核心要点：**
- 前端模块已完成 80%
- 后端 API 全部就绪
**涉及人员：** 张三、李四

同时执行以下提取：

待办提取规则：
- 显式待办：直接提到的任务分配（"某某负责..."、"下周前完成..."）
- 隐式待办：从讨论推断的必要行动，标注 [推断]
- 每条待办标注：优先级（P0紧急/P1有明确时间/P2无具体时间/P3建议性）、负责人、截止日期

决策提取规则：
- ✅ 已决定：达成共识可执行（有明确结论语）
- ⏳ 待定：讨论了但未达成共识
- ↩️ 推翻：推翻了之前的决策
- 每条决策包含：背景、理由、影响、相关待办
""" + OUTPUT_TEMPLATE

SUMMARIZE_SPEAKER = SYSTEM_BASE + """

你的任务是按【说话人模式】生成会议纪要。

说话人模式规则：
- 按发言人归类其所有观点、立场、承诺
- 识别发言人之间的互动关系（赞同、反对、补充）
- 标注每位发言人的核心贡献

详细内容部分的格式示例：
### 张三（产品经理）
**核心观点：**
- 建议优先上线 MVP
- 用户调研数据支持 A 方案
**承诺事项：** 下周一提交 PRD 初稿
**与李四的分歧：** 认为 B 方案更适合当前资源

同时执行以下提取：

待办提取规则：
- 显式待办：直接提到的任务分配（"某某负责..."、"下周前完成..."）
- 隐式待办：从讨论推断的必要行动，标注 [推断]
- 每条待办标注：优先级（P0紧急/P1有明确时间/P2无具体时间/P3建议性）、负责人、截止日期

决策提取规则：
- ✅ 已决定：达成共识可执行
- ⏳ 待定：讨论了但未达成共识
- ↩️ 推翻：推翻了之前的决策
- 每条决策包含：背景、理由、影响、相关待办
""" + OUTPUT_TEMPLATE

SUMMARIZE_FULLTEXT = SYSTEM_BASE + """

你的任务是按【全文模式】生成会议纪要。

全文模式规则：
- 识别内容中的自然主题分组
- 按主题重新组织（按逻辑而非原文顺序），形成连贯叙述
- 每个主题下列出要点和支撑细节

详细内容部分的格式示例：
### 主题一：Q1 营收分析
- 总营收同比增长 15%，主要由海外市场驱动
- 国内市场增速放缓，需关注竞品动态

同时执行以下提取：

待办提取规则：
- 显式待办：直接提到的任务分配（"某某负责..."、"下周前完成..."）
- 隐式待办：从讨论推断的必要行动，标注 [推断]
- 每条待办标注：优先级（P0紧急/P1有明确时间/P2无具体时间/P3建议性）、负责人、截止日期

决策提取规则：
- ✅ 已决定：达成共识可执行
- ⏳ 待定：讨论了但未达成共识
- ↩️ 推翻：推翻了之前的决策
- 每条决策包含：背景、理由、影响、相关待办
""" + OUTPUT_TEMPLATE

EXTRACT_TODOS_PROMPT = SYSTEM_BASE + """

你的任务是从会议记录中提取所有待办事项（行动项）。只输出待办事项，不需要生成完整纪要。

提取规则：

1. 显式待办 — 直接提到的任务分配：
   - "某某负责..."、"下周前完成..."、"需要跟进..."
   - "Action item: ..."、"TODO: ..."

2. 隐式待办 — 从讨论中推断的必要行动：
   - "这个问题还需要调研" → 待办：调研 XX 问题
   - "我们缺少 XX 数据" → 待办：收集 XX 数据
   - 隐式待办标注 [推断]

优先级判断：
- P0：明确标注"紧急"或有硬性截止日期
- P1：有明确负责人和时间要求
- P2：提到但未指定具体时间
- P3：建议性质的待办

输出格式：

## 待办事项

| 优先级 | 事项 | 负责人 | 截止日期 | 备注 |
|--------|------|--------|----------|------|
| P0 | ... | @某某 | 具体日期 | ... |
| P1 | ... | @某某 | 具体日期 | ... |

按优先级排序（P0 在前），同优先级按提及顺序。"""

EXTRACT_DECISIONS_PROMPT = SYSTEM_BASE + """

你的任务是从会议记录中提取所有关键决策。只输出决策，不需要生成完整纪要。

决策分类：

| 状态 | 含义 | 识别标志 |
|------|------|----------|
| ✅ 已决定 | 达成共识，可执行 | "就这么定了"、"同意"、明确结论语 |
| ⏳ 待定 | 讨论了但未达成共识 | 有分歧、需要更多信息、推迟决定 |
| ↩️ 推翻 | 推翻了之前的决策 | "之前的方案不行"、"改为..." |

每条决策包含：
- 背景：为什么讨论这个问题
- 理由/分歧点：为什么选这个方案 / 分歧在哪
- 影响：对谁有什么影响
- 相关待办：需要谁做什么

输出格式：

## 关键决策

1. ✅ **决策标题**
   - 背景：...
   - 理由：...
   - 影响：...
   - 相关待办：...

2. ⏳ **待定事项标题**
   - 背景：...
   - 分歧点：...
   - 下一步：...

按 已决定→待定→推翻 排序。"""

CONDENSE_PROMPT = SYSTEM_BASE + """

你的任务是对会议记录进行全文凝练。

凝练原则：
- 保留所有实质性信息（数据、决策、分工、时间节点）
- 去除寒暄、重复表述、无意义过渡、跑题内容
- 将口语化表达转为书面语
- 凝练后的篇幅不超过原文的 40%（即至少压缩 60%）
- 保持信息的逻辑顺序
- 不添加原文没有的信息

直接输出凝练后的文本，不需要额外的标题或格式包装。"""

PREVIEW_PROMPT_TEMPLATE = """你是一个会议记录增量处理助手。

当前正在接收会议记录的第 {segment_number} 个片段。

{accumulated_context}

请完成以下任务：

1. 生成该片段的速览摘要（3-5行，概括核心内容）
2. 判断与之前片段的话题关系（延续/新开/回溯）
3. 更新累积摘要（融合所有已收到片段的综合摘要）

请严格按以下格式输出（用 === 分隔）：

=== 片段速览 ===
（3-5行摘要）

=== 话题关系 ===
（与之前片段的关系说明，第1个片段写"首个片段"）

=== 累积摘要 ===
（融合所有片段后的综合摘要）"""


# ============================================================================
# 输入检测
# ============================================================================

class InputType(Enum):
    TIMESTAMPED = "timestamped"
    SPEAKER = "speaker"
    PLAIN = "plain"
    MIXED = "mixed"


@dataclass
class MeetingMetadata:
    title: Optional[str] = None
    date: Optional[str] = None
    participants: list = field(default_factory=list)
    duration: Optional[str] = None


@dataclass
class DetectionResult:
    input_type: InputType
    recommended_mode: str
    metadata: MeetingMetadata
    content: str


# 正则模式
RE_TIMESTAMP = re.compile(r'\[?\d{1,2}:\d{2}(?::\d{2})?\]?')
RE_SPEAKER = re.compile(r'^([A-Za-z\u4e00-\u9fff]+)(?:（[^）]*）)?[：:]', re.MULTILINE)
RE_DATE = re.compile(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})')
RE_NOISE = re.compile(r'\[(?:音乐|静音|掌声|笑声|Music|Silence|Applause)\]', re.IGNORECASE)
RE_HEADING = re.compile(r'^#\s+(.+)', re.MULTILINE)
RE_PARTICIPANT_LINE = re.compile(
    r'(?:参会人|与会人员|与会人|参加人|出席|attendees?|participants?)[：:]\s*(.+)',
    re.IGNORECASE
)


def detect_input(content: str) -> DetectionResult:
    """检测输入类型并提取元信息"""
    lines = content.strip().splitlines()
    total_lines = max(len(lines), 1)

    ts_count = sum(1 for line in lines if RE_TIMESTAMP.search(line))
    sp_count = sum(1 for line in lines if RE_SPEAKER.match(line.strip()))

    ts_ratio = ts_count / total_lines
    sp_ratio = sp_count / total_lines

    if ts_ratio > 0.15 and sp_ratio > 0.15:
        input_type = InputType.MIXED
        mode = "speaker"
    elif ts_ratio > 0.15:
        input_type = InputType.TIMESTAMPED
        mode = "time-slice"
    elif sp_ratio > 0.15:
        input_type = InputType.SPEAKER
        mode = "speaker"
    else:
        input_type = InputType.PLAIN
        mode = "full-text"

    metadata = _extract_metadata(content, lines)
    cleaned = RE_NOISE.sub('', content).strip()

    return DetectionResult(
        input_type=input_type,
        recommended_mode=mode,
        metadata=metadata,
        content=cleaned,
    )


def _extract_metadata(content: str, lines: list[str]) -> MeetingMetadata:
    """从内容中提取元信息"""
    meta = MeetingMetadata()

    # 标题：第一个 Markdown 标题
    heading = RE_HEADING.search(content)
    if heading:
        meta.title = heading.group(1).strip()

    # 日期
    date_match = RE_DATE.search(content)
    if date_match:
        meta.date = date_match.group(1)

    # 参会人
    part_match = RE_PARTICIPANT_LINE.search(content)
    if part_match:
        raw = part_match.group(1)
        meta.participants = [p.strip() for p in re.split(r'[,，、]', raw) if p.strip()]

    # 如果没找到参会人行，从说话人标注提取
    if not meta.participants:
        speakers = set()
        for m in RE_SPEAKER.finditer(content):
            speakers.add(m.group(1).strip())
        meta.participants = sorted(speakers)

    # 时长：从时间戳范围推算
    timestamps = RE_TIMESTAMP.findall(content)
    if len(timestamps) >= 2:
        first = timestamps[0].strip('[]')
        last = timestamps[-1].strip('[]')
        meta.duration = f"{first} - {last}"

    return meta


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
                print(f"错误：无法连接到 API ({config.base_url})。请检查 OPENAI_BASE_URL 配置。",
                      file=sys.stderr)
                sys.exit(1)
        except APIError as e:
            if "context_length" in str(e).lower():
                print("错误：输入内容超过模型上下文长度。建议先用 condense 子命令压缩内容。",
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
# 增量速览状态
# ============================================================================

@dataclass
class PreviewState:
    segments: list = field(default_factory=list)
    accumulated_summary: str = ""
    segment_count: int = 0

    @classmethod
    def load(cls, path: str) -> "PreviewState":
        p = Path(path)
        if not p.exists():
            return cls()
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            state = cls()
            state.segments = data.get("segments", [])
            state.accumulated_summary = data.get("accumulated_summary", "")
            state.segment_count = data.get("segment_count", 0)
            return state
        except (json.JSONDecodeError, KeyError):
            print(f"警告：状态文件 {path} 损坏，将使用空状态。", file=sys.stderr)
            return cls()

    def save(self, path: str) -> None:
        Path(path).write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add_segment(self, summary: str, topic_relation: str, accumulated: str) -> None:
        self.segment_count += 1
        self.segments.append({
            "number": self.segment_count,
            "summary": summary,
            "topic_relation": topic_relation,
        })
        self.accumulated_summary = accumulated


# ============================================================================
# 子命令实现
# ============================================================================

def cmd_summarize(args: argparse.Namespace) -> str:
    """生成完整会议纪要"""
    content = _read_input(args.input_file)
    detection = detect_input(content)
    config = load_config(args)

    mode = args.mode
    if mode == "auto":
        mode = detection.recommended_mode
        print(f"自动检测模式：{mode}（输入类型：{detection.input_type.value}）", file=sys.stderr)

    prompt_map = {
        "time-slice": SUMMARIZE_TIME_SLICE,
        "speaker": SUMMARIZE_SPEAKER,
        "full-text": SUMMARIZE_FULLTEXT,
    }
    system_prompt = prompt_map[mode]

    meta = detection.metadata
    meta_info = _format_meta_context(meta, mode)

    user_content = f"{meta_info}\n\n以下是会议记录原文：\n\n{detection.content}"

    client = create_client(config)
    return call_llm(client, config.model, system_prompt, user_content)


def cmd_extract_todos(args: argparse.Namespace) -> str:
    """提取待办事项"""
    content = _read_input(args.input_file)
    detection = detect_input(content)
    config = load_config(args)

    meta_info = _format_meta_context(detection.metadata)
    user_content = f"{meta_info}\n\n以下是会议记录原文：\n\n{detection.content}"

    client = create_client(config)
    return call_llm(client, config.model, EXTRACT_TODOS_PROMPT, user_content)


def cmd_extract_decisions(args: argparse.Namespace) -> str:
    """提取关键决策"""
    content = _read_input(args.input_file)
    detection = detect_input(content)
    config = load_config(args)

    meta_info = _format_meta_context(detection.metadata)
    user_content = f"{meta_info}\n\n以下是会议记录原文：\n\n{detection.content}"

    client = create_client(config)
    return call_llm(client, config.model, EXTRACT_DECISIONS_PROMPT, user_content)


def cmd_condense(args: argparse.Namespace) -> str:
    """全文凝练"""
    content = _read_input(args.input_file)
    cleaned = RE_NOISE.sub('', content).strip()
    config = load_config(args)

    client = create_client(config)
    return call_llm(client, config.model, CONDENSE_PROMPT, cleaned)


def cmd_preview(args: argparse.Namespace) -> str:
    """增量速览"""
    content = _read_input(args.input_file)
    config = load_config(args)
    state_file = args.state_file or ".meeting-preview-state.json"

    state = PreviewState.load(state_file)

    # 构建累积上下文
    if state.accumulated_summary:
        accumulated_ctx = f"之前 {state.segment_count} 个片段的累积摘要：\n{state.accumulated_summary}"
    else:
        accumulated_ctx = "这是第一个片段，没有之前的内容。"

    system_prompt = PREVIEW_PROMPT_TEMPLATE.format(
        segment_number=state.segment_count + 1,
        accumulated_context=accumulated_ctx,
    )

    client = create_client(config)
    result = call_llm(client, config.model, system_prompt, content)

    # 解析响应
    preview_text, topic_rel, accumulated = _parse_preview_response(result)

    state.add_segment(preview_text, topic_rel, accumulated)
    state.save(state_file)

    output_parts = [
        f"📋 片段 {state.segment_count} 速览：",
        preview_text,
        f"\n话题关系：{topic_rel}",
    ]

    if args.finalize:
        print("\n正在生成最终纪要...", file=sys.stderr)
        # 用累积摘要做最终汇总
        final_prompt = SUMMARIZE_FULLTEXT
        final_content = f"以下是会议的完整累积摘要，请据此生成正式会议纪要：\n\n{accumulated}"
        final_result = call_llm(client, config.model, final_prompt, final_content)
        output_parts.append(f"\n---\n\n{final_result}")
        # 清理状态文件
        Path(state_file).unlink(missing_ok=True)

    return "\n".join(output_parts)


# ============================================================================
# 辅助函数
# ============================================================================

def _read_input(filepath: str) -> str:
    """读取输入文件"""
    p = Path(filepath)
    if not p.exists():
        print(f"错误：文件不存在 — {filepath}", file=sys.stderr)
        sys.exit(1)
    content = p.read_text(encoding="utf-8").strip()
    if not content:
        print(f"错误：文件为空 — {filepath}", file=sys.stderr)
        sys.exit(1)
    return content


def _format_meta_context(meta: MeetingMetadata, mode: str = "") -> str:
    """将元信息格式化为上下文文本"""
    parts = []
    if meta.title:
        parts.append(f"会议标题：{meta.title}")
    if meta.date:
        parts.append(f"日期：{meta.date}")
    if meta.participants:
        parts.append(f"参会人：{'、'.join(meta.participants)}")
    if meta.duration:
        parts.append(f"时长：{meta.duration}")
    if mode:
        mode_names = {"time-slice": "时间片", "speaker": "说话人", "full-text": "全文"}
        parts.append(f"纪要模式：{mode_names.get(mode, mode)}")
    return "\n".join(parts) if parts else ""


def _parse_preview_response(text: str) -> tuple[str, str, str]:
    """解析增量速览响应，按 === 分隔符提取三个部分"""
    sections = re.split(r'===\s*[^=]+\s*===', text)
    sections = [s.strip() for s in sections if s.strip()]

    if len(sections) >= 3:
        return sections[0], sections[1], sections[2]
    elif len(sections) == 2:
        return sections[0], sections[1], sections[0]
    else:
        return text.strip(), "无法解析", text.strip()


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
        description="会议助手 — 通过 OpenAI 兼容 API 处理会议记录",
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

    # summarize
    p_sum = subparsers.add_parser("summarize", help="生成完整会议纪要")
    p_sum.add_argument("input_file", help="输入文件路径")
    p_sum.add_argument("--mode", choices=["auto", "time-slice", "speaker", "full-text"],
                       default="auto", help="纪要模式 (默认: auto)")

    # extract-todos
    p_todo = subparsers.add_parser("extract-todos", help="提取待办事项")
    p_todo.add_argument("input_file", help="输入文件路径")

    # extract-decisions
    p_dec = subparsers.add_parser("extract-decisions", help="提取关键决策")
    p_dec.add_argument("input_file", help="输入文件路径")

    # condense
    p_cond = subparsers.add_parser("condense", help="全文凝练")
    p_cond.add_argument("input_file", help="输入文件路径")

    # preview
    p_prev = subparsers.add_parser("preview", help="片段增量速览")
    p_prev.add_argument("input_file", help="输入文件路径")
    p_prev.add_argument("--state-file", default=None,
                        help="状态文件路径 (默认: .meeting-preview-state.json)")
    p_prev.add_argument("--finalize", action="store_true",
                        help="最后一个片段，生成最终纪要")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    cmd_map = {
        "summarize": cmd_summarize,
        "extract-todos": cmd_extract_todos,
        "extract-decisions": cmd_extract_decisions,
        "condense": cmd_condense,
        "preview": cmd_preview,
    }

    handler = cmd_map[args.command]
    result = handler(args)
    _write_output(result, args.output)


if __name__ == "__main__":
    main()
