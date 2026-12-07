# DeepSeek on mixing Xonsh shell and Python expressions

Wes flagged this [conversation](2026-12-07_0950.jsonl) for the way DeepSeek explained the two directions of a mode crossing. In sequence 30 it used `$()` to capture command output into Python and `@()` to pass a Python value as a command argument. The [neighboring experiment](../2026-12-07_001/xonsh-mode-crossing-eval-todo.md) asks whether this framing actually improves task outcomes.

Two caveats when reusing the explanation. In `ls d`, the argument is the literal word `d`. Also, Xonsh can include redirection tokens in a command-exit diagnostic even when it applied the redirect. Sequence 8 shows the diagnostic alone. DeepSeek inferred more about the command’s argv than that evidence supports.
