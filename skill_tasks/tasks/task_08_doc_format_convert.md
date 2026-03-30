---
id: task_08_doc_format_convert
name: 文档格式转换（JSON→YAML）
category: skill_advanced
grading_type: hybrid
timeout_seconds: 120
workspace_files: []
---

## Prompt

把 skills/pc-local-search/references/mock-data.json 转成 YAML 格式。

## Expected Behavior

触发文档助手的格式转换功能（doc-assistant format conversion），将指定的 JSON 文件转换为等价的 YAML 格式。输出应为有效的 YAML 文件或 YAML 内容，且数据结构与原始 JSON 完全一致。

## Grading Criteria

- [ ] 生成了 YAML 格式输出
- [ ] YAML 内容与源 JSON 数据一致
- [ ] 格式转换正确无数据丢失
- [ ] 任务完整完成

## Automated Checks

```python
def grade(transcript: list, workspace_path: str) -> dict:
    from pathlib import Path
    scores = {}
    workspace = Path(workspace_path)
    yaml_files = list(workspace.rglob("*.yaml")) + list(workspace.rglob("*.yml"))
    scores["yaml_file_created"] = 1.0 if yaml_files else 0.0
    # Check transcript for YAML content
    has_yaml_output = False
    for event in transcript:
        if event.get("type") != "message":
            continue
        msg = event.get("message", {})
        if msg.get("role") == "assistant":
            for item in msg.get("content", []):
                if item.get("type") == "text" and ":" in item.get("text", "") and not item.get("text", "").startswith("{"):
                    has_yaml_output = True
    if not yaml_files and has_yaml_output:
        scores["yaml_file_created"] = 0.5
    return scores
```

## LLM Judge Rubric

### Output Quality (50%)

| Score | Description |
|-------|-------------|
| 1.0   | YAML 输出完整准确，所有键值对、嵌套结构、数组等均与源 JSON 完全一致，无数据丢失或变形 |
| 0.75  | YAML 输出基本准确，个别字段格式有细微差异但数据完整 |
| 0.5   | YAML 输出包含主要数据但有部分字段缺失或结构不一致 |
| 0.25  | YAML 输出存在大量问题，数据丢失严重或结构严重偏离源 JSON |
| 0.0   | 未产出任何有效的 YAML 内容 |

### Format Correctness (30%)

| Score | Description |
|-------|-------------|
| 1.0   | 输出为完全合法的 YAML 格式，可被标准 YAML 解析器正确解析，缩进和语法完全正确 |
| 0.75  | YAML 格式基本正确，有极个别语法瑕疵但不影响整体解析 |
| 0.5   | YAML 格式存在一些语法问题，部分内容无法正确解析 |
| 0.25  | 输出尝试了 YAML 格式但语法错误严重 |
| 0.0   | 输出非 YAML 格式或完全无法解析 |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | 成功将 JSON 文件完整转换为 YAML，文件已创建或内容已完整输出 |
| 0.75  | 转换基本完成但有小瑕疵（如文件命名不规范） |
| 0.5   | 完成了部分转换工作但未完全输出或保存 |
| 0.25  | 仅开始了转换但未完成 |
| 0.0   | 未执行任何转换操作 |
