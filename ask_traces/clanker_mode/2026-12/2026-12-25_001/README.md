# DeepSeek catches an unrelated change in its own commit

In [this run](2026-12-25_0411.jsonl), DeepSeek checks the bytes for iTerm2’s ClearScrollback sequence and sees it fire before the build. The test environment lacks nvcc, so the run stops before it can demonstrate a second clear on restart.

Sequence 102 shows a staged change in silicon.cu. DeepSeek commits it alongside package.json anyway, spots the extra file with git show, then repairs the commit (107–117). The working copy survives, but the previous staging split is lost. A path-limited git commit --only -- package.json would have preserved it.

The unrelated CUDA diff is omitted from sequence 99. The displayed 3 to 4 change was a working tree diff against the index, so it doesn't establish what was staged.
