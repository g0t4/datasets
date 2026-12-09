## Capture types

`rewrites` - captures from my AskRewrite command in neovim where I select some code, ask for a change and then it provides auto context (via RAG, yanks, etc) and then I get back new code to replace the selected code ... I also have other context I can selectively choose to add like /file but you won't see that b/c it is stripped out by the command and used to include the full file, you will see the full file in the prompt instead!
`yanks` - mostly FIM requests that relied on yanks to know what to insert, could be AskRewrite too - see prompt to discern
`rag` - mostly FIM requests that relied on RAG for crucial context, though could be AskRewrite too - see prompt to discern

[Model observations](model-observations/README.md) collects task-specific strengths, issues, and ideas for improving prompts and tools.

## Trace review

Install the command from the datasets checkout. An editable install picks up changes to the observer:

```sh
uv tool install --editable ./ask_traces
```

Then run it from any directory:

```sh
trace_observer path/to/first.jsonl path/to/second.json
```

It accepts one or more JSON or JSONL files and prints one JSON record per observation, with the call location and matched text. Findings are informational and exit successfully. Empty output with a successful exit means no rule matched.

The first rule flags unusual standalone `*** End … Patch` spellings in assistant `apply_patch` arguments, including aliases the shim already accepts. The `patch-trailing-text` finding points to the first nonblank line after a recognized footer, including text between patch blocks. Duplicate footers and a new `*** Begin Patch` are allowed. Inspect the next tool result to see whether the spelling mattered. Link recurring examples in the model observations before deciding whether a parser change is worthwhile. To add a detector, register a function in `RULES` that yields findings from a tool call.
