---
id: task_10_xlsx_financial
name: 复杂财务Excel模型
category: skill_advanced
grading_type: hybrid
timeout_seconds: 180
workspace_files: []
---

## Prompt

创建一个项目投资回报分析的 Excel：
- Sheet1 '投入成本'：人力成本、设备成本、运营成本，按Q1-Q4分列
- Sheet2 '收入预测'：产品收入、服务收入，按Q1-Q4分列
- Sheet3 '汇总分析'：引用前两个sheet的数据，计算每季度净利润、累计利润、ROI
所有数字用公式关联，不要硬编码。

## Expected Behavior

触发 xlsx 技能，生成包含多个工作表的 Excel 文件。Sheet1 和 Sheet2 包含基础数据，Sheet3 通过跨表公式引用前两个表的数据进行汇总分析计算。所有计算均使用公式而非硬编码数值。

## Grading Criteria

- [ ] 生成了 .xlsx 文件
- [ ] 包含三个Sheet（投入成本、收入预测、汇总分析）
- [ ] 汇总分析Sheet引用前两个Sheet数据
- [ ] 使用公式关联而非硬编码数据
- [ ] 包含Q1-Q4分列数据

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

### Multi-sheet Structure (30%)

| Score | Description |
|-------|-------------|
| 1.0   | Excel 包含3个工作表，命名分别为'投入成本'、'收入预测'、'汇总分析'，结构完全符合要求 |
| 0.75  | 包含3个工作表但命名有细微差异（如使用英文名或略有不同的中文名） |
| 0.5   | 包含工作表但数量不足3个或结构有明显偏差 |
| 0.25  | 仅创建了单个工作表，未按要求分表 |
| 0.0   | 未创建任何有效的工作表结构 |

### Formula Usage (30%)

| Score | Description |
|-------|-------------|
| 1.0   | Sheet3 完全使用跨表公式引用 Sheet1 和 Sheet2 的数据，净利润=收入-成本，累计利润使用累加公式，ROI 计算正确，无硬编码数值 |
| 0.75  | 主要使用了跨表公式，个别计算有小问题但整体公式逻辑正确 |
| 0.5   | 部分使用了公式但混有硬编码数值，或跨表引用不完整 |
| 0.25  | 极少使用公式，大量数据为硬编码 |
| 0.0   | 完全未使用公式或未创建 Sheet3 的计算内容 |

### Data Completeness (20%)

| Score | Description |
|-------|-------------|
| 1.0   | 所有要求的数据项均已包含：投入成本（人力/设备/运营 x Q1-Q4）、收入预测（产品/服务 x Q1-Q4）、汇总分析（净利润/累计利润/ROI x Q1-Q4） |
| 0.75  | 主要数据项完整，个别行或列有遗漏 |
| 0.5   | 包含部分数据项但有明显遗漏（如缺少某类成本或某个季度） |
| 0.25  | 数据严重不完整，大量必需项缺失 |
| 0.0   | 未包含任何有效数据 |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | .xlsx 文件已成功创建，所有要求均已满足，文件可正常打开和使用 |
| 0.75  | 文件已创建且基本可用，有轻微问题 |
| 0.5   | 文件已创建但功能不完整或存在影响使用的问题 |
| 0.25  | 文件创建过程中出现问题，结果不完整 |
| 0.0   | 未成功创建 .xlsx 文件 |
