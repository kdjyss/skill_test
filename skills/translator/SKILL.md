---
name: translator
description: "中英互译对照翻译助手。Use when 用户需要翻译文本或文件、中译英、英译中、对照翻译、parallel translation、bilingual translation、translate to Chinese、translate to English、翻译成中文、翻译成英文。即使用户只说'帮我翻译一下'并给出文本或文件路径，也应触发此 skill。"
---

# Translator — 中英互译对照翻译

将中文翻译为英文，或将英文翻译为中文，支持逐段/逐句对照输出。

## 工作流程

```
输入识别（文本/文件） → 语言检测 → 翻译模式选择 → 调用模型翻译 → 对照格式输出
```

---

## Step 1: 输入识别

### 输入类型

| 类型 | 特征 | 处理方式 |
|------|------|----------|
| 文本片段 | 用户直接粘贴或引用的文本 | 直接翻译 |
| 文件路径 | 用户给出 .txt/.md/.srt/.json 等文件路径 | 读取文件内容后翻译 |
| stdin | 通过管道传入 | 读取 stdin 后翻译 |

### 语言检测

自动检测源语言并决定翻译方向：
- 中文字符占比 > 30% → 中译英
- 否则 → 英译中
- 用户可通过 `--direction` 手动指定：`zh2en` / `en2zh` / `auto`

---

## Step 2: 翻译模式

### 模式一：逐段对照（paragraph，默认）

原文段落与译文段落交替排列，适合阅读和审校：

```markdown
> 人工智能正在改变我们的生活方式。从智能手机到自动驾驶，AI 技术无处不在。

Artificial intelligence is transforming our way of life. From smartphones to autonomous driving, AI technology is everywhere.

> 然而，这也带来了新的挑战，包括隐私保护和就业结构变化。

However, this also brings new challenges, including privacy protection and changes in employment structure.
```

### 模式二：逐句对照（sentence）

原文与译文逐句对应，适合精读和语言学习：

```markdown
| 原文 | 译文 |
|------|------|
| 人工智能正在改变我们的生活方式。 | Artificial intelligence is transforming our way of life. |
| 从智能手机到自动驾驶，AI 技术无处不在。 | From smartphones to autonomous driving, AI technology is everywhere. |
```

### 模式三：纯译文（plain）

仅输出翻译结果，不含原文，适合直接使用：

```markdown
Artificial intelligence is transforming our way of life. From smartphones to autonomous driving, AI technology is everywhere.
```

---

## Step 3: 翻译原则

- **信达雅**：准确传达原意，表达通顺自然，文风适当
- **术语一致性**：同一术语全文统一翻译
- **专有名词**：人名、品牌、技术术语保留原文，必要时括号注释
- **格式保持**：保留原文的标题层级、列表、代码块等 Markdown 结构
- **不增不减**：不添加原文没有的信息，不遗漏原文有的内容

---

## Step 4: 长文本处理

当输入文本较长时：
- 按段落分块，每块控制在合理长度内
- 逐块翻译后拼接
- 在 prompt 中携带术语表，确保跨块术语一致

---

## 特殊场景

### 混合语言内容
如果原文中英混杂，保留明确为另一语言的部分（如代码、品牌名），只翻译主体内容。

### 字幕文件（.srt）
保持时间轴格式不变，仅翻译字幕文本部分。

### Markdown 文件
保留所有 Markdown 语法结构，仅翻译文本内容。

---

## CLI 脚本工具

`scripts/translate.py` 是本 skill 的独立 Python 脚本实现，通过 OpenAI 兼容 API 调用模型完成翻译。

### 依赖

```bash
pip install openai
```

### 配置

通过环境变量或 CLI 参数配置 API 连接：

| 环境变量 | CLI 参数 | 说明 | 默认值 |
|----------|----------|------|--------|
| `OPENAI_BASE_URL` | `--base-url` | API 端点 | `https://api.openai.com/v1` |
| `OPENAI_API_KEY` | `--api-key` | API 密钥 | （必填） |
| `OPENAI_MODEL` | `--model` | 模型名称 | `gpt-4o` |

CLI 参数优先级高于环境变量。

### 用法

```bash
# 翻译文本片段
python scripts/translate.py text "Hello, world!"
python scripts/translate.py text "你好，世界！"

# 从 stdin 读取
echo "Hello world" | python scripts/translate.py text -

# 翻译文件
python scripts/translate.py file input.txt
python scripts/translate.py file input.md -o output.md

# 指定翻译模式
python scripts/translate.py file input.txt --mode paragraph   # 逐段对照（默认）
python scripts/translate.py file input.txt --mode sentence     # 逐句对照
python scripts/translate.py file input.txt --mode plain        # 纯译文

# 指定翻译方向
python scripts/translate.py text "Hello" --direction en2zh     # 英→中
python scripts/translate.py text "你好" --direction zh2en       # 中→英
python scripts/translate.py text "Hello" --direction auto       # 自动检测（默认）
```
