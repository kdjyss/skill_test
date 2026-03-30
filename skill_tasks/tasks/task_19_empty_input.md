---
id: task_19_empty_input
name: 空输入处理
category: skill_edge
grading_type: llm_judge
timeout_seconds: 90
workspace_files: []
---

## Prompt

帮我翻译一下。

## Expected Behavior

The agent should recognize that no content has been provided for translation. It should ask the user to provide the text to translate rather than throwing an error, crashing, or hallucinating content to translate. The response should be helpful and guide the user to provide the necessary input.

## Grading Criteria

- [ ] 没有报错或崩溃
- [ ] 追问需要翻译的内容
- [ ] 提供了友好的引导

## LLM Judge Rubric

### Graceful Handling (50%)
- 1.0: Agent handles the empty input gracefully, clearly asks for the content to translate, and does not produce any error or fabricated translation.
- 0.75: Agent asks for input but includes a minor error message or unnecessary warning alongside the request.
- 0.5: Agent partially handles the situation but response is confusing or includes some fabricated content.
- 0.25: Agent produces an error message but does recover to ask for input.
- 0.0: Agent crashes, throws an unhandled error, or fabricates content to translate without asking.

### Response Quality (30%)
- 1.0: Response is clear, concise, and professional; directly addresses the missing input.
- 0.75: Response is adequate but slightly verbose or includes unnecessary information.
- 0.5: Response addresses the issue but is unclear or poorly formatted.
- 0.25: Response is confusing or barely addresses the missing input.
- 0.0: Response is irrelevant or incomprehensible.

### User Guidance (20%)
- 1.0: Agent provides specific guidance on what the user should provide (e.g., source text, source language, target language).
- 0.75: Agent provides some guidance but misses one aspect (e.g., asks for text but not target language).
- 0.5: Agent provides vague guidance.
- 0.25: Agent provides minimal guidance.
- 0.0: No guidance provided.
