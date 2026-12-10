# Qwen4 large-context Neovim smoke test

The user was testing an interactive slowdown and asked Qwen4-35B-A3B to open the biggest files in ask-openai.nvim and explain the repo. The final request reached 108,954 prompt tokens (104,448 cached). This gives the UI a realistic workload. The trace has no before/after measurement of editor responsiveness.

Qwen ranked files by line count, read the chat viewer and agents frontend itself, and delegated four other areas. While the readers ran in the background, Qwen issued five bounded sleeps between turns. It kept control of the investigation. Three readers returned findings. When the predictions reader hit its recursion limit of 200, Qwen read the relevant functions itself and explained that fallback in its final answer.

Of 260 JSONL records, 194 are delegate progress notices for the harness. Counting them as decisions by the parent model would substantially misrepresent the run.
