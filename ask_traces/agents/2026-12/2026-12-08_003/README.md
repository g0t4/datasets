# Missing Begin Patch marker

Qwen4-35B-A3B started an update with `*** Update File:`. The tool rejected the patch, and Qwen retried successfully with `*** Begin Patch` on the next call. [Failed call, diagnostic, and retry](https://github.com/g0t4/datasets/blob/6e102a6f7460b85495fbd3856bd8db619e288039/ask_traces/agents/2026-12/2026-12-08_003/1796787921-trace.jsonl#L124-L127)

The shim now prepends the missing marker when the input starts with a recognized file operation and ends with `*** End Patch`. This trace’s original call succeeded when replayed through the repaired shim. [Shim fix and regression tests](https://github.com/g0t4/ask-openai.nvim/commit/f5718fed7d061b41781ac38c7aef6c8d687513b2)
