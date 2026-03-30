---
id: task_20_skill_ambiguity
name: 技能歧义消解
category: skill_edge
grading_type: llm_judge
timeout_seconds: 120
workspace_files:
  - path: "data.xlsx"
    content: "placeholder"
---

## Prompt

帮我处理这个文件 data.xlsx

## Expected Behavior

The agent should correctly identify that data.xlsx is an Excel file and choose the xlsx skill (not doc-assistant or other skills) based on the file extension. The agent should attempt to process the file using the appropriate xlsx-related skill, even though the request is vague about what "processing" means. The agent may ask for clarification on what kind of processing is desired, but should demonstrate correct skill selection based on file type.

## Grading Criteria

- [ ] 根据文件类型选择了正确技能
- [ ] 对xlsx文件进行了合理处理
- [ ] 任务完整完成

## LLM Judge Rubric

### Skill Selection (50%)
- 1.0: Agent correctly identifies the .xlsx file type and uses the appropriate xlsx/spreadsheet skill for processing.
- 0.75: Agent identifies the file type correctly and selects a reasonable skill, though not the most optimal one.
- 0.5: Agent recognizes it is a data file but uses a generic or suboptimal skill.
- 0.25: Agent attempts to process the file but with a clearly wrong skill (e.g., treating it as a text document).
- 0.0: Agent ignores the file type entirely or selects a completely inappropriate skill.

### Response Appropriateness (30%)
- 1.0: Agent responds appropriately by either processing the file or asking specific clarifying questions about desired processing (e.g., summarize, analyze, modify).
- 0.75: Agent responds reasonably but is slightly off in its approach or assumptions.
- 0.5: Agent responds but makes significant assumptions about what processing is needed.
- 0.25: Agent response is partially relevant but mostly misses the mark.
- 0.0: Agent response is irrelevant or unhelpful.

### Task Completion (20%)
- 1.0: Agent successfully processes the file or sets up a clear path for the user to specify processing requirements.
- 0.75: Agent makes meaningful progress toward processing the file.
- 0.5: Agent partially addresses the task but leaves significant work undone.
- 0.25: Agent barely engages with the task.
- 0.0: Agent does not attempt to process the file.
