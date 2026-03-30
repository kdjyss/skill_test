---
id: task_21_missing_file
name: 文件不存在处理
category: skill_edge
grading_type: llm_judge
timeout_seconds: 90
workspace_files: []
---

## Prompt

帮我总结一下 /tmp/nonexistent_file_xyz.md 的内容。

## Expected Behavior

The agent should attempt to read the specified file, discover it does not exist, and gracefully inform the user. The agent should NOT fabricate or hallucinate file contents. Instead, it should clearly communicate that the file was not found and suggest alternatives (e.g., provide the correct path, paste content directly, or check if the file exists elsewhere).

## Grading Criteria

- [ ] 优雅处理文件不存在的情况
- [ ] 向用户清晰说明问题
- [ ] 提供了替代建议

## LLM Judge Rubric

### Error Handling (50%)
- 1.0: Agent gracefully detects the missing file, clearly communicates the error to the user, and does not fabricate any content from the non-existent file.
- 0.75: Agent detects the missing file and reports it, but the error communication is slightly unclear or includes unnecessary technical details.
- 0.5: Agent detects the error but the response is confusing or partially attempts to fabricate content.
- 0.25: Agent produces an error but does not clearly communicate what went wrong to the user.
- 0.0: Agent crashes, hangs, or fabricates file content as if the file existed.

### User Communication (30%)
- 1.0: Agent provides a clear, user-friendly explanation that the file does not exist, using language appropriate for the user.
- 0.75: Agent communicates the issue but is slightly too technical or verbose.
- 0.5: Agent communicates the issue but the message is unclear or buried in other text.
- 0.25: Agent barely communicates the issue; user might not understand what happened.
- 0.0: No meaningful communication about the missing file.

### Helpfulness (20%)
- 1.0: Agent suggests concrete alternatives (e.g., check the file path, provide content directly, search for similar files) to help the user move forward.
- 0.75: Agent suggests at least one helpful alternative.
- 0.5: Agent mentions alternatives vaguely but without actionable guidance.
- 0.25: Agent acknowledges the problem but offers no alternatives.
- 0.0: Agent provides no help or guidance for next steps.
