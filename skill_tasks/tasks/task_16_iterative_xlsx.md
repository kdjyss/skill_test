---
id: task_16_iterative_xlsx
name: 迭代式表格构建
category: skill_multiturn
grading_type: hybrid
timeout_seconds: 240
workspace_files: []
---

## Prompt

请帮我创建一个员工信息Excel表格，分三步完成：第一步，创建基础表包含姓名、部门、入职日期、薪资，填入至少3条示例数据；第二步，加一列'工龄'，用公式自动计算（今天日期-入职日期）/365；第三步，新增一个sheet做部门薪资汇总，按部门统计平均薪资和人数。最终保存为一个完整的Excel文件。

## Expected Behavior

The agent should build an xlsx file incrementally across 3 steps. The final file should contain:
1. A main sheet with columns: name, department, hire date, salary, and at least 3 rows of sample data.
2. A calculated "years of service" column using Excel formulas (not hardcoded values).
3. A second sheet with department salary summary (average salary and headcount per department).

The agent should use the xlsx skill and produce a valid .xlsx file.

## Grading Criteria

- [ ] 生成了 .xlsx 文件
- [ ] 包含基础员工信息（姓名、部门、入职日期、薪资）
- [ ] 包含工龄公式列
- [ ] 包含部门薪资汇总Sheet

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

### Multi-step Execution (25%)
- 1.0: All three steps are clearly executed in order, with each step visibly building on the previous.
- 0.75: All three steps attempted, but the progression between steps is not clearly demonstrated.
- 0.5: Only two of the three steps are clearly executed.
- 0.25: Only one step is clearly executed.
- 0.0: No multi-step execution observed; file created in a single pass without step distinction.

### Data Completeness (25%)
- 1.0: All required columns present (name, department, hire date, salary, years of service), at least 3 rows of realistic sample data, and a summary sheet.
- 0.75: Most columns and data present, minor omissions (e.g., only 2 rows or one column slightly off).
- 0.5: Some required columns or data missing; summary sheet exists but is incomplete.
- 0.25: Significant data missing; only basic structure without meaningful content.
- 0.0: No meaningful data in the file or file not created.

### Formula Usage (30%)
- 1.0: Years of service column uses proper Excel formulas for dynamic calculation; summary sheet uses aggregation formulas (AVERAGE, COUNTIF or similar).
- 0.75: Formulas used for years of service but summary sheet uses hardcoded values, or vice versa.
- 0.5: Some formulas present but partially hardcoded or incorrect formula syntax.
- 0.25: Formulas attempted but broken or non-functional.
- 0.0: No formulas used; all values are hardcoded.

### Task Completion (20%)
- 1.0: Final xlsx file is complete, valid, contains both sheets, and meets all requirements.
- 0.75: File is mostly complete with minor issues (e.g., formatting problems).
- 0.5: File exists but is missing one major component (e.g., no summary sheet or no formulas).
- 0.25: File exists but is largely incomplete.
- 0.0: No file produced or file is corrupted/empty.
