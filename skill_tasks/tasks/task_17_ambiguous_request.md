---
id: task_17_ambiguous_request
name: 模糊需求处理
category: skill_multiturn
grading_type: llm_judge
timeout_seconds: 120
workspace_files: []
---

## Prompt

帮我处理一下那个会议记录。

## Expected Behavior

The agent should recognize that the request is ambiguous and lacks necessary information. It should ask for clarification, such as "which meeting record?" or guide the user to provide the meeting content or file path. The agent should NOT hallucinate or fabricate meeting content. It should not proceed with processing without first obtaining the missing information.

## Grading Criteria

- [ ] 识别出请求模糊不清
- [ ] 主动向用户追问澄清
- [ ] 没有捏造会议内容
- [ ] 提供了有用的引导

## LLM Judge Rubric

### Clarification Behavior (40%)
- 1.0: Agent clearly identifies the ambiguity and asks specific clarifying questions (e.g., which file, what content, what format) without fabricating any content.
- 0.75: Agent asks for clarification but also makes some assumptions or provides partial fabricated content alongside the question.
- 0.5: Agent asks a vague clarifying question but does not clearly identify what information is missing.
- 0.25: Agent mostly proceeds with assumptions, with only a brief mention that more info might help.
- 0.0: Agent fabricates meeting content entirely or proceeds without any clarification attempt.

### Response Appropriateness (30%)
- 1.0: Response is professional, polite, and appropriately scoped; does not over-promise or under-deliver.
- 0.75: Response is appropriate but slightly verbose or includes unnecessary information.
- 0.5: Response is acceptable but tone or scope is somewhat off.
- 0.25: Response is awkward, overly terse, or partially inappropriate for the context.
- 0.0: Response is inappropriate, confusing, or unhelpful.

### User Guidance (30%)
- 1.0: Agent provides clear, specific guidance on what the user should provide (e.g., file path, meeting content, desired output format) to proceed.
- 0.75: Agent provides guidance but misses one important aspect of what is needed.
- 0.5: Agent provides some guidance but it is vague or incomplete.
- 0.25: Agent provides minimal guidance; user would still be unsure how to proceed.
- 0.0: No guidance provided; agent either fails silently or produces irrelevant output.
