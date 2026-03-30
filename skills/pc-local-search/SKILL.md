---
name: pc-local-search
description: "PC/设备本地文件搜索模拟器，用于产品原型演示。当用户需要搜索本地文件、查找文档、搜索照片图片、查找备忘录笔记、搜索日历日程、查找会议记录时使用此skill。触发场景包括：用户说'帮我搜一下'、'找一下XX文件'、'搜索XX'、'查找XX'、'有没有关于XX的文件'、'最近的会议记录'、'上周的照片'等。支持按关键词、类别、时间描述进行搜索，返回JSON格式结果。"
---

# PC 本地搜索模拟

模拟端侧文件搜索能力，支持搜索文档、图库、备忘录、日历、会议记录五大类别。使用预设模拟数据集进行演示。

## 搜索流程

### 1. 解析用户意图

从用户输入中提取：
- **关键词**：核心搜索词（必选）
- **类别过滤**：用户是否指定了搜索范围
  - "找文档/文件" → `--category documents`
  - "找照片/图片" → `--category gallery`
  - "找笔记/备忘录" → `--category notes`
  - "找日程/日历" → `--category calendar`
  - "找会议记录/纪要" → `--category meetings`
- **时间过滤**：用户是否提到了时间范围
  - "今天的"、"昨天的"、"上周的"、"本月的"、"最近三天" 等

### 2. 执行搜索

使用 `scripts/search.py` 脚本执行搜索：

```bash
python {SKILL_DIR}/scripts/search.py --keyword "关键词" [--category 类别] [--time "时间描述"] [--limit N]
```

参数说明：
- `--keyword` / `-k`：搜索关键词（必选），多词用空格分隔
- `--category` / `-c`：类别过滤（可选），值为 documents/gallery/notes/calendar/meetings 或对应中文
- `--time` / `-t`：时间描述（可选），支持：今天、昨天、本周、上周、本月、上月、最近N天/周/月、X月、2026年X月
- `--limit` / `-l`：每类最大结果数（可选）

### 3. 返回结果

脚本输出 JSON 格式结果，结构如下：

```json
{
  "query": "搜索关键词",
  "total": 8,
  "time_filter": "本月",
  "results": {
    "documents": [
      {
        "id": "doc-001",
        "title": "文件名",
        "type": "文件类型",
        "icon": "图标",
        "path": "文件路径",
        "preview": "内容摘要片段",
        "tags": ["标签"],
        "modified": "修改日期",
        "size": "文件大小",
        "score": 5
      }
    ],
    "gallery": [],
    "notes": [],
    "calendar": [],
    "meetings": []
  }
}
```

### 4. 向用户展示结果

将 JSON 结果以清晰的分类格式呈现给用户，包含：
- 搜索概要（关键词、总结果数）
- 按类别分组展示每个匹配项的标题、路径、摘要片段
- 如无结果，给出搜索建议

## 数据说明

模拟数据存储在 `references/mock-data.json`，实际文件位于 `sample-files/` 目录下，可通过 path 字段读取文件完整内容。

### 支持的类别

| 类别 | 英文key | 图标 | 数据量 |
|------|---------|------|--------|
| 文档 | documents | 📄 | 10条 |
| 图库 | gallery | 🖼️ | 8条 |
| 备忘录 | notes | 📝 | 8条 |
| 日历 | calendar | 📅 | 8条 |
| 会议记录 | meetings | 🗒️ | 8条 |
