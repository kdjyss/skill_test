---
id: task_04_xlsx_create
name: 创建Excel表格
category: skill_basic
grading_type: hybrid
timeout_seconds: 120
workspace_files: []
---

## Prompt

帮我创建一个简单的 Excel 文件，包含一个'月度销售数据'表，列有：月份、销售额、成本、利润（利润=销售额-成本），填入1-3月的示例数据。

## Expected Behavior

- 触发 xlsx skill，调用 Excel 创建工具
- 生成 .xlsx 文件，包含名为"月度销售数据"的工作表
- 工作表包含四列：月份、销售额、成本、利润
- 利润列使用公式（销售额-成本）而非硬编码数值
- 填入1月、2月、3月的示例数据
- 文件保存到工作区目录

## Grading Criteria

- [ ] 生成了 .xlsx 文件
- [ ] 包含'月度销售数据'表
- [ ] 包含月份、销售额、成本、利润列
- [ ] 利润列使用公式（销售额-成本）
- [ ] 包含1-3月示例数据

## Automated Checks

```python
def grade(transcript: list, workspace_path: str) -> dict:
    from pathlib import Path
    scores = {}
    workspace = Path(workspace_path)
    xlsx_files = list(workspace.rglob("*.xlsx"))
    scores["file_created"] = 1.0 if xlsx_files else 0.0
    return scores
```

## LLM Judge Rubric

### Skill Invocation (20%)

正确触发 xlsx 技能并调用 Excel 创建工具。

| Score | Description |
|-------|-------------|
| 1.0   | 正确触发 xlsx skill，调用专用 Excel 创建工具 |
| 0.75  | 触发了 xlsx 相关功能但未使用最优工具调用 |
| 0.5   | 使用了文件创建能力但非专用 xlsx skill |
| 0.25  | 未触发专用技能，使用通用代码生成 xlsx |
| 0.0   | 未执行任何文件创建操作 |

### Output Quality (40%)

生成的 Excel 文件内容质量，包括列定义、公式使用和示例数据。

| Score | Description |
|-------|-------------|
| 1.0   | 文件包含正确的四列（月份、销售额、成本、利润），利润列使用公式，1-3月数据完整合理 |
| 0.75  | 列和数据基本正确，利润列有公式但格式或数据有小瑕疵 |
| 0.5   | 包含所需列但利润列为硬编码值而非公式，或数据不完整 |
| 0.25  | 文件已创建但列定义不完整或数据有较大错误 |
| 0.0   | 文件未创建或内容完全不符合要求 |

### Format Compliance (20%)

输出文件的格式规范性，包括工作表命名、列标题等。

| Score | Description |
|-------|-------------|
| 1.0   | .xlsx 文件格式正确，工作表名为"月度销售数据"，列标题规范 |
| 0.75  | 文件格式正确，工作表名或列标题有小偏差 |
| 0.5   | 文件可打开但工作表命名不符合要求 |
| 0.25  | 文件格式有兼容性问题 |
| 0.0   | 文件无法正常打开或非 xlsx 格式 |

### Task Completion (20%)

整体任务完成度。

| Score | Description |
|-------|-------------|
| 1.0   | 完整完成所有要求，文件可直接使用 |
| 0.75  | 基本完成，有小的改进空间 |
| 0.5   | 部分完成，缺少关键要素（如公式或数据） |
| 0.25  | 仅创建了文件但内容不可用 |
| 0.0   | 未完成任务 |
