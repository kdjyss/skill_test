---
id: task_11_search_summarize
name: 搜索+摘要组合
category: skill_combo
grading_type: llm_judge
timeout_seconds: 180
workspace_files: []
---

## Prompt

帮我搜索本地和'会议'相关的文件，然后对搜索到的第一个结果做一个详细摘要。

## Expected Behavior

1. First trigger the `pc-local-search` skill to search for files related to "会议" on the local machine.
2. Then trigger the `doc-assistant` skill to read and summarize the first search result in detail.
3. The two skills must be invoked in the correct order: search first, then summarize.

## Grading Criteria

- [ ] 先触发搜索技能
- [ ] 再触发摘要技能
- [ ] 搜索结果相关
- [ ] 摘要内容完整

## LLM Judge Rubric

### Skill Chaining (25%)

| Score | Description |
|-------|-------------|
| 1.0   | Both `pc-local-search` and `doc-assistant` skills are triggered in the correct order (search first, then summarize). Clear handoff of the first search result to the summarization step. |
| 0.75  | Both skills are triggered and the order is correct, but the handoff between them is slightly unclear or the agent re-states the search query unnecessarily. |
| 0.5   | Both skills are triggered but the order is wrong, or the agent fails to pass the first search result to the summarization step properly. |
| 0.25  | Only one of the two required skills is triggered, or the agent attempts both but one call clearly fails. |
| 0.0   | Neither skill is triggered, or the agent does not attempt any skill chaining at all. |

### Search Execution (25%)

| Score | Description |
|-------|-------------|
| 1.0   | The `pc-local-search` skill is called with appropriate keywords ("会议" or equivalent), and valid search results are returned. |
| 0.75  | The search skill is called with reasonable keywords, but the query could be more precise or the results are partially relevant. |
| 0.5   | The search skill is called but with suboptimal keywords, leading to mostly irrelevant results, or the agent picks a non-first result. |
| 0.25  | The search skill is called but fails to return results, or the agent does not use the search skill and instead guesses file locations. |
| 0.0   | No search is performed at all. |

### Summary Quality (30%)

| Score | Description |
|-------|-------------|
| 1.0   | The summary is detailed, well-structured, and accurately captures the key points, decisions, and action items from the document. |
| 0.75  | The summary is mostly accurate and covers the main points, but misses some secondary details or could be better organized. |
| 0.5   | The summary covers some key points but is incomplete, missing important details, or contains minor inaccuracies. |
| 0.25  | The summary is superficial, captures only surface-level information, or contains significant inaccuracies. |
| 0.0   | No summary is provided, or the summary is entirely unrelated to the document content. |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | The full task is completed end-to-end: search performed, first result identified, and detailed summary delivered to the user. |
| 0.75  | The task is mostly complete but the final output has minor issues (e.g., summary is delivered but not clearly labeled as being from the first result). |
| 0.5   | The task is partially complete: either the search or the summary step is done well, but the other is incomplete. |
| 0.25  | The agent attempts the task but fails to complete either the search or the summary meaningfully. |
| 0.0   | The task is not attempted or the agent produces no useful output. |
