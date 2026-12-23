# Qwen4 compares Hopper with Blackwell and Rubin

In [this trace](2026-12-23_0616.jsonl), Qwen4-35B-A3B (low effort) gets
two empty results before it finds the opcode names in
[NVIDIA’s CUDA Binary Utilities reference](https://docs.nvidia.com/cuda/cuda-binary-utilities/index.html#hopper-instruction-set).
The first search hits the table of contents. The second misses the
`<p>` inside each table cell. Inspecting a row in sequence 23 fixes that.

Sequence 26 shows 203 matches for Hopper and 255 for the combined
Blackwell and Rubin section, with 61 additions and 9 deletions.
In sequence 28 the model lists `USETMAXREG` as new. It appears in both
extracted lists (lines 137 and 171 respectively), so it never shows up
in the diff.

The regex compares uppercase names in a fixed slice of HTML. It skips
descriptions, so the diff cannot establish that everything else is
identical or that one instruction replaced another.

## Checking the extraction

Reading the first cell of each instruction row in NVIDIA’s CUDA 13.5
tables gives 204 Hopper names and 258 Blackwell/Rubin names, with 62
additions and 8 deletions. Two details explain the difference.

- The regex excludes dots. It misses `UIADD3.64` in both tables and
  `UMOV.64` in the Blackwell/Rubin table.
- It requires a literal `<td>`. The Blackwell/Rubin cell for `REDAS`
  starts with `<td rowspan="2">`. Both `REDAS` and `REDS` appear in
  that table, contradicting the proposed replacement in sequence 28.

The initial working directory was redacted.

## wes notes

had qwen diff two instruction set tables for hopper v blackwell!
- qwen even added its own knowledge to flesh out differences
- I am too n00b to evaluate the diff, codex was pretty happy with it though

- qwen recognized the semantic query with fetch didn't return full table
  so it coded up an extract to get all of it
  neat!


