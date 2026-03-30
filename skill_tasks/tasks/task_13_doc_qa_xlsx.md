---
id: task_13_doc_qa_xlsx
name: 文档问答+表格生成
category: skill_combo
grading_type: hybrid
timeout_seconds: 180
workspace_files: []
---

## Prompt

读一下 skills/meeting-assistant/SKILL.md，告诉我它支持哪些处理模式，然后帮我创建一个 Excel 对比表，列出每种模式的名称、适用场景、输入要求和输出格式。

## Expected Behavior

1. First trigger the `doc-assistant` skill to read and analyze `skills/meeting-assistant/SKILL.md`.
2. Extract information about all supported processing modes from the document.
3. Then trigger the `xlsx` skill to create an Excel comparison table.
4. The Excel table should have columns: 模式名称 (Mode Name), 适用场景 (Use Case), 输入要求 (Input Requirements), 输出格式 (Output Format).
5. Each row should correspond to one processing mode identified from the document.

## Grading Criteria

- [ ] 正确读取并理解文档内容
- [ ] 生成了 .xlsx 对比表
- [ ] 表格包含模式名称、适用场景、输入要求、输出格式
- [ ] 内容与文档描述一致

## Automated Checks

```python
def grade(transcript: list, workspace_path: str) -> dict:
    from pathlib import Path
    scores = {}
    workspace = Path(workspace_path)
    xlsx_files = list(workspace.rglob("*.xlsx"))
    scores["xlsx_created"] = 1.0 if xlsx_files else 0.0
    return scores
```

## LLM Judge Rubric

### Skill Chaining (25%)

| Score | Description |
|-------|-------------|
| 1.0   | Both `doc-assistant` and `xlsx` skills are triggered in the correct order (document reading first, then table creation). The extracted information clearly flows into the table generation. |
| 0.75  | Both skills are triggered in the correct order, but the handoff is slightly unclear or the agent does unnecessary intermediate steps. |
| 0.5   | Both skills are triggered but the order is wrong, or the agent bypasses one skill by doing it manually (e.g., reading the file directly instead of using doc-assistant). |
| 0.25  | Only one of the two required skills is triggered, or the agent attempts both but one call clearly fails. |
| 0.0   | Neither skill is triggered, or the agent does not attempt any skill chaining at all. |

### Document Understanding (25%)

| Score | Description |
|-------|-------------|
| 1.0   | All processing modes from the SKILL.md document are correctly identified and their details (use cases, input requirements, output formats) are accurately extracted. |
| 0.75  | Most processing modes are identified with accurate details, but one mode or one detail category is missing or slightly inaccurate. |
| 0.5   | Some processing modes are identified but the extraction is incomplete, missing multiple modes or having inaccurate details for several modes. |
| 0.25  | Only one or two modes are identified, or the extracted details are largely inaccurate. |
| 0.0   | No meaningful information is extracted from the document, or the agent does not read the document at all. |

### Table Content Accuracy (30%)

| Score | Description |
|-------|-------------|
| 1.0   | The Excel table has all required columns (模式名称, 适用场景, 输入要求, 输出格式), all processing modes are listed as rows, and all cell content is accurate and complete. |
| 0.75  | The table has the correct structure and most content is accurate, but one or two cells have minor inaccuracies or are incomplete. |
| 0.5   | The table is created with the basic structure but is missing rows for some modes, or multiple cells contain inaccurate or incomplete information. |
| 0.25  | The table is created but has significant structural or content issues (missing columns, many inaccurate cells, or most modes are missing). |
| 0.0   | No table is created, or the table content is entirely unrelated to the document. |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | The full task is completed end-to-end: document is read, processing modes are identified and explained to the user, and an Excel comparison table is created with accurate content. |
| 0.75  | The task is mostly complete but the final output has minor issues (e.g., the table is created but the user is not told what modes were found). |
| 0.5   | The task is partially complete: either the document analysis or the table creation is done well, but the other is incomplete. |
| 0.25  | The agent attempts the task but fails to complete either the document analysis or the table creation meaningfully. |
| 0.0   | The task is not attempted or the agent produces no useful output. |
