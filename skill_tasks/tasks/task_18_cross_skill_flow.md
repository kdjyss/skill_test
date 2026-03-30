---
id: task_18_cross_skill_flow
name: 跨技能完整工作流
category: skill_multiturn
grading_type: llm_judge
timeout_seconds: 300
workspace_files: []
---

## Prompt

请帮我完成以下完整工作流：1）搜索本地最近的会议记录文件；2）把找到的会议记录整理成正式的会议纪要；3）将纪要翻译成英文；4）基于会议要点制作一个简要的PPT总结。请按顺序执行每一步并输出结果。

## Expected Behavior

The agent should chain 4 different skills in sequence:
1. pc-local-search: Search for recent meeting record files on the local system.
2. meeting-assistant: Organize the found meeting record into formal meeting minutes.
3. translator: Translate the meeting minutes into English.
4. pptx: Create a summary PPT based on the meeting key points.

Each step should build on the output of the previous step, demonstrating cross-skill workflow orchestration. The agent should handle the case where no meeting files are found gracefully.

## Grading Criteria

- [ ] 执行了本地搜索
- [ ] 整理了会议纪要
- [ ] 完成了英文翻译
- [ ] 生成了PPT总结

## LLM Judge Rubric

### Skill Chaining (30%)
- 1.0: All 4 skills are triggered in the correct order (search, meeting-assistant, translator, pptx), with clear transitions between each.
- 0.75: At least 3 skills triggered in order; one skill is skipped or out of sequence but the flow is mostly intact.
- 0.5: Only 2 skills are clearly triggered; the workflow is partially executed.
- 0.25: Only 1 skill is triggered; the agent fails to chain skills effectively.
- 0.0: No skill chaining observed; agent provides a monolithic response without invoking distinct skills.

### Workflow Coherence (30%)
- 1.0: Each step clearly builds on the previous step's output; data flows naturally from search results to minutes to translation to PPT.
- 0.75: Most steps are coherent but one transition is weak or forced.
- 0.5: Some coherence between steps but significant gaps in the data flow.
- 0.25: Steps are mostly disconnected; outputs do not clearly feed into subsequent steps.
- 0.0: No coherence; steps appear entirely independent with no data flow.

### Output Quality (20%)
- 1.0: Each step produces high-quality, well-formatted output appropriate to its task.
- 0.75: Most steps produce good output; one step's output is noticeably weaker.
- 0.5: Output quality is mediocre across steps or inconsistent.
- 0.25: Output quality is poor for most steps.
- 0.0: No meaningful output produced.

### Task Completion (20%)
- 1.0: All 4 steps are completed (or gracefully handled if blocked by missing data), with clear final deliverables.
- 0.75: Most steps completed; minor gaps in final deliverables.
- 0.5: Only half the workflow is completed.
- 0.25: Minimal progress through the workflow.
- 0.0: Workflow not executed; no meaningful progress.
