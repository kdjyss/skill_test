---
id: task_15_progressive_doc
name: 渐进式文档处理
category: skill_multiturn
grading_type: llm_judge
timeout_seconds: 240
workspace_files: []
---

## Prompt

请对 skills/doc-assistant/SKILL.md 做以下三步处理：第一步，先总结这个文件的主要内容；第二步，把功能列表部分转成思维导图格式；第三步，对思维导图内容用正式风格进行润色。请依次输出每一步的结果。

## Expected Behavior

The agent should trigger the doc-assistant skill 3 times in sequence (summary, mindmap conversion, polish), maintaining context across all steps. Each step should build on the output of the previous step, demonstrating progressive document transformation. The final output should contain all three results clearly labeled.

## Grading Criteria

- [ ] 第一步完成内容总结
- [ ] 第二步完成思维导图转换
- [ ] 第三步完成正式风格润色
- [ ] 三步结果保持上下文连贯

## LLM Judge Rubric

### Multi-step Execution (30%)
- 1.0: All three steps are executed in correct order, each clearly producing distinct output.
- 0.75: All three steps attempted, but one step's output is weak or partially missing.
- 0.5: Only two of the three steps are clearly executed.
- 0.25: Only one step is clearly executed; others are vague or missing.
- 0.0: No multi-step execution observed; single monolithic response without step distinction.

### Content Quality per Step (30%)
- 1.0: Each step produces high-quality, accurate content appropriate to its task (summary is concise, mindmap is structured, polish is formal).
- 0.75: Most steps produce good content, one step is noticeably weaker.
- 0.5: Content is mediocre across steps or one step has significant quality issues.
- 0.25: Content quality is poor for most steps; inaccurate or superficial.
- 0.0: Content is largely irrelevant, fabricated, or nonsensical.

### Context Continuity (20%)
- 1.0: Each step clearly builds on the previous step's output; the mindmap is derived from the summary, and the polish refines the mindmap.
- 0.75: Context is mostly maintained but one transition between steps is weak.
- 0.5: Some context carried forward but steps feel partially disconnected.
- 0.25: Minimal context continuity; steps appear largely independent.
- 0.0: No context continuity; each step ignores previous outputs entirely.

### Task Completion (20%)
- 1.0: All three steps are fully completed with clear, well-formatted output for each.
- 0.75: All steps completed but formatting or presentation could be improved.
- 0.5: Task is partially completed; one step is missing or incomplete.
- 0.25: Only one step is completed satisfactorily.
- 0.0: Task is not completed; no meaningful output produced.
