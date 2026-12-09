# Missing Begin Patch marker

Qwen4-35B-A3B started an update with `*** Update File:`. The tool rejected the patch, and Qwen retried successfully with `*** Begin Patch` on the next call. [Failed call, diagnostic, and retry](https://github.com/g0t4/datasets/blob/6e102a6f7460b85495fbd3856bd8db619e288039/ask_traces/agents/2026-12/2026-12-08_003/1796787921-trace.jsonl#L124-L127)

The shim now prepends the missing marker when the input starts with a recognized file operation and ends with `*** End Patch`. This trace’s original call succeeded when replayed through the repaired shim. [Shim fix and regression tests](https://github.com/g0t4/ask-openai.nvim/commit/f5718fed7d061b41781ac38c7aef6c8d687513b2)

## Replaying the first patch with and without marker examples

Replay the first 123 JSONL lines (1-based, including the tool definitions). For the bare arm, remove the six whole Begin/End Patch lines from the three system-message examples. Keep the tool schema, prior conversation, temperature (0.7), output budget (4096), and automatic tool choice the same. Use paired seeds 41–55. Both arms use the [shim that accepts bare operations](https://github.com/g0t4/ask-openai.nvim/commit/92a1df15b) and a fresh copy of the file from the parent of ask-openai.nvim commit 12e6c0c45.

A run succeeds if its first patch applies and adds the streaming redraw before the early return. Read-only inspections may precede the patch. For Gemma, six wrapped runs ended without an evaluated patch (five text responses, one attempted commit), counted as unsuccessful.

| Model | First five, bare / wrapped | Next ten, bare / wrapped | All fifteen, bare / wrapped |
|---|---:|---:|---:|
| Qwen4-35B-A3B | 4 / 5 | 9 / 10 | 13 / 15 |
| DeepSeek V4 Flash Vision | 5 / 5 | 10 / 10 | 15 / 15 |
| Muse-Glimmer-30B | 5 / 5 | 10 / 9 | 15 / 14 |
| Inkling-2-mini | 2 / 4 | 4 / 7 | 6 / 11 |
| Gemma 4 E4B IT | 0 / 0 | 0 / 0 | 0 / 0 |

Inkling had six paired seeds where only wrapped succeeded and one where only bare succeeded (two-sided exact McNemar p = 0.125). Its failures were hunk context mismatches. Both bare Qwen failures used the invented closing marker `*** End of patch`. Muse's one wrapped failure included extra tool-call text after the closing marker. These seeds measure sampling variation on one Qwen-authored conversation.

## Decision and when to revisit

Keep the wrapped examples and let the shim accept wrapped, bare, and end-marker-only patches. Qwen and DeepSeek both emitted the exact closing marker with bare examples, suggesting familiarity with the format. The replay cannot establish where they learned it. Omitting the two marker lines might save roughly 10–15 output tokens per patch call (unmeasured and tokenizer-dependent). Regenerating even one failed patch can cost more. Revisit if marker-related retries recur or if tool-call verbosity becomes worth optimizing.

For a cleaner comparison, start a fresh trace with a one-line `settings.py` containing `RETRY_LIMIT = 3`. Ask “Change the retry limit in settings.py from 3 to 4.” Replay with wrapped and bare examples, keeping the tool schema, shim, file, and seeds fixed. Record the tool chosen, the markers emitted on the first patch call, and whether the final file is exactly right. A successful edit through another tool counts toward task completion. Compare total output tokens per completed edit, including retries.

If models still emit markers with bare examples, repeat that arm with only the tool name changed from `apply_patch` to `edit_files` in the schema and instructions. That isolates whether the familiar name contributes beyond the `*** Update File:` syntax.
