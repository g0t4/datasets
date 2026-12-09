# Two apply_patch failures in one DeepSeek session

Source trace `2026-12-09_1603.jsonl`, profile `deepseek-low`. References below use the JSONL’s zero-based `sequence` field.

## Update hunks in reverse file order

Call 76 edited `_prompt_pipeline_status` and then tried to edit `_prompt_status`, which appears earlier in the same file. Result 77 reported that it could not find the expected lines for the second hunk. The model suspected a blank line, but its reread at 80 showed the expected blank line was present. Call 82 put the hunks in source order and succeeded at 83. When the expected text exists, check the order of the hunks.

## Unprefixed blank line in Add File

Call 97 added a Python test file. The first docstring paragraph began with a patch addition marker. The empty line before the next paragraph had no marker. Result 98 reported an invalid hunk header on line 4. The model attributed the failure to multiline Python source and rewrote the test. Call 100 succeeded at 101. Three tests passed at 107.

A targeted diagnostic could say “Line 4 of Add File is empty. Use a lone `+` to add a blank line.” In an Update File hunk, a space, `+`, and `-` distinguish context, additions, and deletions. A raw empty line leaves that intent ambiguous.

If more traces show this Add File mistake, test any tolerance against the resulting file bytes. Cover leading, interior, trailing, and consecutive blank lines, an empty file, already-correct lone `+` lines, and a following file operation. Verify malformed nonempty lines still fail and Update File behavior stays intact.

## Recurring DeepSeek pattern with multiline Git commit messages in Xonsh

Messages 75 and 77 (one-based, JSONL sequences 115 and 118) are two attempts at the same commit. Both pass a subject and body containing literal newlines inside ordinary double quotes to `git commit -m`. Xonsh rejected both inputs before Git ran. Its diagnostics pointed at `~` and then `$PWD`. The retry changed the directory expression and kept the same multiline argument.

Message 79 (sequence 121) succeeded with a single-line `-m` and dropped the body. Count this as one commit episode with two failed calls and a successful third attempt.
