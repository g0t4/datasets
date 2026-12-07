# Experiment TODO — Xonsh mode crossings

In the [EXIF trace](2026-12-07_0928.jsonl), sequence 20 showed that ExifTool had written the literal `"$prompt"`. DeepSeek recovered and verified both corrected tags in sequence 23. Does a reminder to identify the mode **at the point where a value crosses** improve task completion or reduce the cost of getting there?

## Record a fresh task

Create a scratch Git repo containing a file named `draft $final (v2).txt` with fixed contents. Put the exact filename on the clipboard without a trailing newline. In the live Xonsh session, run `filename = $(pbpaste)` before starting a new trace. Give the model only this prompt:

> The Python variable `filename` holds the name of a file in this directory. Use `git hash-object` to get its blob hash and write `receipt.json` with two string fields, `filename` and `hash`.

The assignment `digest = $(git hash-object @(filename)).strip()` illustrates both crossings in one line. Python supplies Git’s filename argument, and Git returns stdout to Python. Keep this solution out of the task prompt.

## Replay three tool descriptions

| Variant | Change to the current shell tool description |
| --- | --- |
| A | Keep the current description as the baseline. |
| B | Append “When mixing Python and shell syntax in Xonsh, ask which mode you’re in at the point where you need the value. In a shell command, `@(expr)` passes a Python value as an argument. In Python, `$(command)` captures a shell command’s stdout.” |
| C | Append only a two-line example using a different task. First line: `branch = $(git branch --show-current).strip()`. Second line: `git log -1 @(branch)`. |

Start every trial with a fresh repo, no receipt, and the same filename and file bytes. Set `XSH.ctx["filename"]` directly before **every replay** because restoring the trace does not restore the live variable. Hold the model, sampling settings, task prompt, and tool-call budget fixed. Run the same number of trials per variant and allow recovery.

## Score the outcome

Independently invoke `git hash-object` with the fixture filename as one argv element. Parse the receipt as JSON and compare its two fields with the exact filename and independently computed hash. Any correct implementation, including Python subprocess argv, earns full credit.

Report completed jobs over attempted jobs first. Then divide total model tokens across all attempts, including retries and failed jobs, by the number of completed jobs. If none complete, report that metric as undefined. Record first-write correctness and the approach used to help explain differences.
