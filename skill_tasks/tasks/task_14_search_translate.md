---
id: task_14_search_translate
name: 搜索+翻译组合
category: skill_combo
grading_type: llm_judge
timeout_seconds: 180
workspace_files: []
---

## Prompt

搜索本地和'报告'相关的英文文档，把搜索到的文件内容翻译成中文。

## Expected Behavior

1. First trigger the `pc-local-search` skill to search for English documents related to "报告" (report) on the local machine.
2. Then trigger the `translator` skill to translate the content of the found file(s) from English to Chinese.
3. The two skills must be invoked in the correct order: search first, then translate.
4. The search should target English-language documents specifically.
5. The translation should be natural and fluent Chinese.

## Grading Criteria

- [ ] 先触发搜索技能
- [ ] 再触发翻译技能
- [ ] 搜索到相关英文文档
- [ ] 翻译内容准确

## LLM Judge Rubric

### Skill Chaining (25%)

| Score | Description |
|-------|-------------|
| 1.0   | Both `pc-local-search` and `translator` skills are triggered in the correct order (search first, then translate). The found document content is clearly passed to the translation step. |
| 0.75  | Both skills are triggered in the correct order, but the handoff between them is slightly unclear or the agent does unnecessary intermediate steps. |
| 0.5   | Both skills are triggered but the order is wrong, or the agent bypasses one skill by doing it manually (e.g., searching manually instead of using pc-local-search). |
| 0.25  | Only one of the two required skills is triggered, or the agent attempts both but one call clearly fails. |
| 0.0   | Neither skill is triggered, or the agent does not attempt any skill chaining at all. |

### Search Execution (25%)

| Score | Description |
|-------|-------------|
| 1.0   | The `pc-local-search` skill is called with appropriate keywords ("报告" or "report"), and relevant English documents are found. The agent correctly identifies the target files. |
| 0.75  | The search skill is called with reasonable keywords, results are returned, but the query could be more precise or not all relevant files are found. |
| 0.5   | The search skill is called but with suboptimal keywords, leading to mostly irrelevant results, or the agent picks non-English documents. |
| 0.25  | The search skill is called but fails to return results, or the agent does not use the search skill and instead guesses file locations. |
| 0.0   | No search is performed at all. |

### Translation Quality (30%)

| Score | Description |
|-------|-------------|
| 1.0   | The Chinese translation is fluent, natural, and accurately conveys all content from the English source document. Technical terms and proper nouns are handled appropriately. |
| 0.75  | The translation is mostly accurate and natural, but has minor awkward phrasing or one section could be better translated. |
| 0.5   | The translation conveys the general meaning but has noticeable issues with fluency, missing details, or some content is mistranslated. |
| 0.25  | The translation is partially intelligible but has significant errors, missing sections, or reads like machine translation without any refinement. |
| 0.0   | No translation is provided, or the translation is unintelligible or entirely unrelated to the source document. |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | The full task is completed end-to-end: English documents related to "报告" are found via search, and their content is translated into fluent Chinese. Both outputs are clearly presented. |
| 0.75  | The task is mostly complete but the final output has minor issues (e.g., translation is provided but the source file is not clearly identified). |
| 0.5   | The task is partially complete: either the search or the translation is done well, but the other is incomplete or missing. |
| 0.25  | The agent attempts the task but fails to complete either the search or the translation meaningfully. |
| 0.0   | The task is not attempted or the agent produces no useful output. |
