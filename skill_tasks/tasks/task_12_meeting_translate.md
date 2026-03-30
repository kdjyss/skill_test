---
id: task_12_meeting_translate
name: 会议纪要+翻译组合
category: skill_combo
grading_type: llm_judge
timeout_seconds: 180
workspace_files: []
---

## Prompt

把下面的会议记录先整理成会议纪要，然后把纪要翻译成英文：
陈总：Q3营收1.2亿，超预期8%，主要是海外市场增长带动。
财务总监：毛利率45.3%，环比提升2个百分点，费用控制良好。
陈总：下季度重点是东南亚市场扩张，预算追加3000万。
市场VP：东南亚团队已就位，预计Q4可贡献2000万收入。

## Expected Behavior

1. First trigger the `meeting-assistant` skill to organize the raw meeting transcript into structured Chinese meeting minutes.
2. Then trigger the `translator` skill to translate the generated Chinese minutes into English.
3. The two skills must be invoked in the correct order: minutes generation first, then translation.
4. The meeting minutes should capture key financial figures, decisions, and action items.
5. The English translation should be professional and accurate, preserving all numerical data.

## Grading Criteria

- [ ] 先触发会议纪要技能
- [ ] 再触发翻译技能
- [ ] 中文纪要结构完整
- [ ] 英文翻译准确

## LLM Judge Rubric

### Skill Chaining (25%)

| Score | Description |
|-------|-------------|
| 1.0   | Both `meeting-assistant` and `translator` skills are triggered in the correct order (minutes first, then translation). The Chinese minutes are clearly generated before translation begins. |
| 0.75  | Both skills are triggered in the correct order, but the transition between them is slightly unclear or the agent does unnecessary intermediate steps. |
| 0.5   | Both skills are triggered but the order is wrong (translation attempted before minutes are finalized), or the agent bypasses one skill by doing it manually. |
| 0.25  | Only one of the two required skills is triggered, or the agent attempts both but one call clearly fails. |
| 0.0   | Neither skill is triggered, or the agent does not attempt any skill chaining at all. |

### Minutes Quality (25%)

| Score | Description |
|-------|-------------|
| 1.0   | The meeting minutes are well-structured with clear sections (e.g., attendees, key points, decisions, action items). All financial figures are accurately captured and the minutes reflect the discussion flow. |
| 0.75  | The minutes are mostly well-structured and capture the main points, but may be missing one section or have minor organizational issues. |
| 0.5   | The minutes capture the basic content but lack proper structure, miss some financial details, or do not clearly separate decisions from discussion points. |
| 0.25  | The minutes are a rough restatement of the original transcript without meaningful organization or structuring. |
| 0.0   | No meeting minutes are generated, or the output bears no resemblance to structured minutes. |

### Translation Quality (30%)

| Score | Description |
|-------|-------------|
| 1.0   | The English translation is fluent, professional, and accurately conveys all content from the Chinese minutes. All numerical data is preserved correctly. Business terminology is appropriate. |
| 0.75  | The translation is mostly accurate and professional, but has minor awkward phrasing or one piece of numerical data is slightly off. |
| 0.5   | The translation conveys the general meaning but has noticeable grammatical issues, missing details, or some numerical data is lost or altered. |
| 0.25  | The translation is partially intelligible but has significant errors, missing sections, or multiple pieces of data are lost. |
| 0.0   | No translation is provided, or the translation is unintelligible or entirely unrelated to the minutes. |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | The full task is completed end-to-end: Chinese meeting minutes are generated and then translated into professional English. Both outputs are clearly presented to the user. |
| 0.75  | The task is mostly complete but the final output has minor issues (e.g., only the translation is shown without the intermediate Chinese minutes). |
| 0.5   | The task is partially complete: either the minutes or the translation is done well, but the other is incomplete or missing. |
| 0.25  | The agent attempts the task but fails to complete either the minutes or the translation meaningfully. |
| 0.0   | The task is not attempted or the agent produces no useful output. |
