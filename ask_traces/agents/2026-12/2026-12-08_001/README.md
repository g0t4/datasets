# Qwen4 investigates reasoning recall

Asked whether it could see its own reasoning from previous turns, Qwen initially said the harness dropped it. The interesting part is what Qwen did once asked to test that answer. It exercised the plugin’s Lua message builder, compared requests against the running vLLM server, and rendered a sample conversation with the deployed model’s processor. Adding prior reasoning took the prompt from 43 to 51 tokens. The rendered prompt showed exactly where the marker landed. Those checks gave the user a way to distinguish what reached the prompt from what Qwen could reliably recall. See JSONL lines 43, 104, and 130 (1-based).

## Why the counting test fooled us

The user initially noticed only the tool call and thought Qwen had skipped counting. Then they spotted the count in the reasoning and were excited to see it there. Both the user and Qwen missed that the assistant’s ordinary content on the same tool-call message also counted all the way to “seventy-three” (line 137). When Qwen recalled 73, either field could have supplied it. Qwen’s later claim that the number appeared only in reasoning is contradicted by its own message.

The garage-codeword trial made that detail easy to verify (lines 148–151). ChatGPT suggested this trial. The user asked Qwen for exactly `READY` and prohibited tools. Qwen put the six objects and their initials in reasoning, replied with exactly `READY`, then returned the matching codeword and objects on the next turn. That is one successful recall through the frontend. It leaves recall frequency open.

The shared trace omits incidental local file listings, unrelated process and container inventory, and deployment details. Redactions are marked inline.

## Tell agents which shell runs remote commands

Build21 uses Xonsh as its remote login shell. In lines 85–86, Qwen used the local `run_bash` tool to send a Bash snippet over SSH. Xonsh interpreted the remote command, and `ls` received the literal argument `$d`. Qwen selected Bash explicitly on its next attempt, and the directory listing ran (lines 87–88).

Suggested agent instruction: “SSH commands on Build21 run under Xonsh by default. For a Bash script, invoke Bash explicitly on the remote host, e.g. `ssh build21.lan bash -s < script.sh`.”

## How we got here

We considered having `run_bash` invoke Bash on remote hosts. What changed our minds was Qwen’s next move: after the first failure, it chose remote Bash on its own. Xonsh printed the same warning on that retry even though Bash had successfully listed the snapshot’s files. That gave us a narrower idea to test: offer a hint on the first failure and skip it once the agent has explicitly selected Bash. [Original failure and retry](./1796748466-trace.jsonl#L85-L88) · [`run_bash` hint implementation](https://github.com/g0t4/mcp-server-commands/blob/3b6d678f7cbd643b93a43c893f0e27e9b3d855ae/src/mcp_server_commands/processes.py#L343-L361)

All six replayed retries selected remote Bash. Only the three hinted retries listed files inside a snapshot, and none of the six retrieved the template. The hint combined an explanation of the remote login shell with a concrete `ssh HOST bash -s` example. Would the example alone have helped just as much? An example-only replay at the same seeds would let someone test that question.

## One-turn SSH failure-hint eval

We replayed the shared trace through line 86 against `qwen4-35b-a3b` on Build21, with the original tool definitions and prior reasoning fields. We compared the recorded failure alone with the same failure plus the proposed SSH/Xonsh hint. We sampled one next turn per arm at each of three paired seeds (11, 22, 33), temperature 0.7, capped at 1,800 completion tokens. We inspected the six generated read-only commands and executed them against Build21.

| First retry | Original failure | With hint |
| --- | ---: | ---: |
| Selected Bash on the remote | 3/3 | 3/3 |
| Listed files inside a snapshot | 0/3 | 3/3 |
| Retrieved chat template contents | 0/3 | 0/3 |

All hinted retries chose `bash -s` with a quoted heredoc. Two baseline retries failed on quoting and the third listed snapshot paths. The hinted commands inspected the first snapshot, which lacked the template. Two exited nonzero and one masked the missing file through a pipeline. The original recorded run also used a quoted heredoc without a hint. This small replay supports the hint as a quoting aid. It does not measure end-to-end completion or establish that Qwen needs a hint to recover.
