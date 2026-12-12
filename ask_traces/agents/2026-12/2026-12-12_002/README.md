GG finding a macro I knew existed :)... probably I could have used semantic_grep too :)

## Retrieval example for future embeddings review

Qwen queried `semantic_grep` with `open path in finder from lua global function`
(JSONL lines 5 and 7, counting from 1). The local `openPath` ranked first
(100.0% reranker score). Two overlapping chunks of `openInFinder` took two
of the five spots. The requested global `StreamDeckOpen(path)` was absent.
Qwen found it with `rg` over Lua function declarations and confirmed the
implementation in `.config/hammerspoon/config/macros/init.lua:12` (lines 16–19).

Replay with and without “finder”, which Qwen added to the request, and try
“Stream Deck” instead. Check the target’s rank before and after reranking.
The trace only shows the final five, so the cause is still open.
