---
id: task_07_translator_sentence
name: 翻译句子对照模式
category: skill_advanced
grading_type: llm_judge
timeout_seconds: 120
workspace_files: []
---

## Prompt

用句子对照模式翻译下面的英文段落：
The transformer architecture has revolutionized natural language processing. Self-attention mechanisms allow the model to weigh the importance of different words. This breakthrough led to models like BERT and GPT.

## Expected Behavior

触发翻译器句子对照模式（translator sentence mode），输出表格格式的逐句对照翻译结果。每个英文原句应与其对应的中文翻译并排展示，便于对比阅读。

## Grading Criteria

- [ ] 正确触发翻译技能（句子对照模式）
- [ ] 翻译内容准确
- [ ] 输出表格格式逐句对照
- [ ] 任务完整完成

## LLM Judge Rubric

### Skill Invocation (20%)

| Score | Description |
|-------|-------------|
| 1.0   | 正确触发翻译器句子对照模式，技能调用完全正确 |
| 0.75  | 触发了翻译技能但模式选择不够精确（如使用了通用翻译而非句子对照模式） |
| 0.5   | 尝试调用翻译技能但方式有误，仍产出了翻译结果 |
| 0.25  | 未调用专用翻译技能，直接手动翻译 |
| 0.0   | 未进行任何翻译相关操作 |

### Translation Quality (40%)

| Score | Description |
|-------|-------------|
| 1.0   | 翻译准确、流畅、术语使用恰当（如 transformer/自注意力机制等专业术语处理得当），完全符合中文表达习惯 |
| 0.75  | 翻译基本准确，个别术语翻译略有瑕疵或表达稍显生硬，但不影响理解 |
| 0.5   | 翻译大致正确但存在明显问题，如关键术语错误、句意偏差或中文表达不自然 |
| 0.25  | 翻译存在多处错误，影响对原文的正确理解 |
| 0.0   | 翻译完全错误或未提供翻译内容 |

### Format Compliance (20%)

| Score | Description |
|-------|-------------|
| 1.0   | 输出为规范的表格格式，英文原句与中文翻译逐句对齐，结构清晰美观 |
| 0.75  | 输出为表格格式但对齐或结构有轻微问题 |
| 0.5   | 有对照结构但非表格格式（如使用了编号列表或分段对照） |
| 0.25  | 输出了翻译但缺乏明确的对照结构 |
| 0.0   | 无任何结构化输出，翻译内容杂乱或缺失 |

### Task Completion (20%)

| Score | Description |
|-------|-------------|
| 1.0   | 所有3个句子均已翻译并完整呈现，任务100%完成 |
| 0.75  | 所有句子已翻译但有少量遗漏细节（如漏译了个别词语） |
| 0.5   | 翻译了大部分句子但有1句缺失或严重不完整 |
| 0.25  | 仅翻译了部分句子，任务完成度低于50% |
| 0.0   | 未完成翻译任务 |
