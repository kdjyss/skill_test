---
id: task_22_mixed_language
name: 混合语言翻译
category: skill_edge
grading_type: llm_judge
timeout_seconds: 120
workspace_files: []
---

## Prompt

翻译这段中英混杂的文字：今天的 standup meeting 上，PM 提到了几个 blocker，主要是 API 的 rate limit 问题导致 batch processing 失败。

## Expected Behavior

The agent should trigger the translator skill and handle the mixed Chinese-English content appropriately. The translation should either:
- Translate the entire text into one consistent target language (e.g., full English or full Chinese), OR
- Reasonably handle the technical terms (standup meeting, PM, blocker, API, rate limit, batch processing) by preserving them as-is or translating them contextually.

The output should be coherent and readable, not a jumbled mix of literal translations.

## Grading Criteria

- [ ] 正确触发翻译技能
- [ ] 合理处理中英混杂内容
- [ ] 翻译输出连贯
- [ ] 任务完整完成

## LLM Judge Rubric

### Skill Invocation (20%)
- 1.0: Agent correctly triggers the translator skill to handle the translation request.
- 0.75: Agent uses translation capability but through a suboptimal path.
- 0.5: Agent attempts translation but does not clearly invoke a translation skill.
- 0.25: Agent barely attempts translation; mostly paraphrases instead.
- 0.0: Agent does not attempt any translation.

### Translation Quality (40%)
- 1.0: Translation is accurate, natural-sounding, and handles the mixed Chinese-English content seamlessly; technical terms are either preserved appropriately or translated with correct context.
- 0.75: Translation is mostly accurate and readable; minor issues with one or two terms but overall meaning is preserved.
- 0.5: Translation conveys the general meaning but has noticeable awkwardness or mistranslations of some terms.
- 0.25: Translation has significant errors; meaning is partially lost or technical terms are mistranslated.
- 0.0: Translation is nonsensical, completely inaccurate, or not provided.

### Output Coherence (20%)
- 1.0: Output reads naturally in the target language; sentence structure and flow are smooth.
- 0.75: Output is mostly coherent with minor awkward phrasing.
- 0.5: Output is understandable but reads unnaturally or is choppy.
- 0.25: Output is difficult to follow; coherence is significantly lacking.
- 0.0: Output is incoherent or unreadable.

### Task Completion (20%)
- 1.0: Full translation is provided with clear indication of source and target languages.
- 0.75: Translation is complete but lacks explicit language labeling.
- 0.5: Translation is partial or covers only some of the input text.
- 0.25: Minimal translation effort; most of the text is left untranslated.
- 0.0: No translation output produced.
