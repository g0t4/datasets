inkling-2-mini predicts how to render ErrorOnlyPanel in the chat viewer.

## Eval candidate — can Inkling fix both issues?

Inkling spotted the missing `+` in `ErrorOnlyPanel.append_to()` while reasoning, but only completed the branch at the cursor in `print_message()`. Wes hit the syntax error next.

Replay the same input with the original single-hunk instructions as a baseline. Once the harness can apply separate hunks, try allowing a second edit for a clear correctness issue directly tied to the prediction. The current format would require repeating all the intervening code.

Score the cursor edit, the missing `+` fix, and unrelated changes separately. A full pass applies cleanly, renders the error through the new branch, and leaves unrelated code untouched.
