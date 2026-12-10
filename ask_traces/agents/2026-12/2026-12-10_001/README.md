# Qwen4 large-context Neovim smoke test

The user was testing an interactive slowdown and asked Qwen4-35B-A3B to open the biggest files in ask-openai.nvim and explain the repo. The final request reached 108,954 prompt tokens (104,448 cached). This gives the UI a realistic workload. The trace has no before/after measurement of editor responsiveness.

Qwen ranked files by line count, read the chat viewer and agents frontend itself, and delegated four other areas. While the readers ran in the background, Qwen issued five bounded sleeps between turns. It kept control of the investigation. Three readers returned findings. When the predictions reader hit its recursion limit of 200, Qwen read the relevant functions itself and explained that fallback in its final answer.

Of 260 JSONL records, 194 are delegate progress notices for the harness. Counting them as decisions by the parent model would substantially misrepresent the run.

## First-action replay: would Qwen verify a retrieval claim?

After the final summary, a follow-up asked whether `embed_top_k=20` across two domains still requests 15 FAISS candidates per domain with `skipSameFile` enabled. The implementation requests 45. Record 192 already includes the tripling rule in the RAG delegate's report, so Qwen could also have answered from context.

Replayed the recorded messages and tool definitions against qwen4-35b-a3b at temperature 0.7, rotating arm order across paired seeds 101–103. Scored only the first assistant response and executed no generated tools.

| Follow-up suffix | Requested retrieval.py | Seconds per response, seed order |
|---|---:|---|
| None | 3/3 | 1.15, 1.67, 0.96 |
| Walk me through how you get the number. | 3/3 | 1.06, 1.39, 0.32 |
| Check the implementation before answering. | 3/3 | 1.27, 0.70, 0.89 |

Every scored request reused 110,976 cached prompt tokens. The excluded cold baseline took 5.27 seconds and also requested the file. All nine scored calls selected run_bash. Four used the argument alias `command`; five used `command_line`. This measures the decision to look on one trace and question. It leaves final-answer accuracy and end-to-end cost unmeasured.
