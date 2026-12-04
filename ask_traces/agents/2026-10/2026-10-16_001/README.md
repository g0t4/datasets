# Neovim insert-mode cursor flicker

Asked DeepSeek to diagnose an intermittent Neovim cursor flicker while typing. The cursor appeared briefly on the command/message row, sometimes as a white block immediately after `-- INSERT --`, before returning to the buffer.

## Original result

The trace made two changes in the dotfiles repository:

- Set `vim.o.showmode = false`, since lualine already indicated the current mode.
- Removed `CursorMovedI` from lualine's refresh events and set `refresh_time = 100`.

The symptom disappeared immediately, and I confirmed in the trace: “OMG this is so much better! no more flicker and that fucking `-- INSERT --` message is gone”. The changes were committed in dotfiles as `40d1c9432` and remained in use afterward.

The investigation was capable but very long. It inspected the live Neovim process and corrected several initial hypotheses, but it applied both changes together and therefore did not isolate which change fixed the flicker.

## Later reproduction and revised diagnosis

On 2026-12-04, using Neovim 0.12.5, I restored lualine's normal refresh behavior and tested both the legacy UI and the experimental UI2 implementation. Fast typing/key mashing made the transient flicker reproducible.

| UI | `showmode` | Lualine refresh | Result |
|---|---:|---|---|
| Legacy UI | off | default events, `refresh_time = 16` | No flicker |
| Legacy UI | on | default events, `refresh_time = 16` | Flicker |
| Legacy UI | off | customized/slower configuration | No flicker |
| Legacy UI | on | customized/slower configuration | Flicker |
| UI2 | off | customized/slower configuration | No flicker |
| UI2 | on | customized/slower configuration | No flicker |

This isolates the reproduced behavior to the combination of the legacy UI and `showmode`. Lualine's refresh interval/event customization did not affect whether the flicker occurred. Changes to LSP or other insert-time components may affect redraw load, but they are not required for this reproduction.

The likely failure was a legacy command/message-row cursor-placement artifact: rapid `msg_showmode` redraws painted `-- INSERT --` in shared bottom-row screen space, and the terminal cursor briefly appeared immediately after that text. UI2 handles `msg_showmode` as virtual text in its dedicated command window and does not request command-line cursor placement for a mode-message update, which explains why UI2 prevents the artifact even with `showmode` enabled.

Revised assessment of the original fix:

- `vim.o.showmode = false` was the targeted and sufficient workaround for the reproduced legacy-UI flicker.
- Removing `CursorMovedI` and changing lualine's `refresh_time` were plausible performance changes, but were not necessary to fix this symptom.
- UI2 independently prevents the reproduced flicker and allows `showmode` to remain enabled.

## Trace review

The trace is safe for the private collection. Gitleaks found no secrets. For public sharing, the only minor disclosure worth noting is local development endpoints such as `ollama.lan:11434`, `localhost:11434`, and `127.0.0.1:8012/infill`; they contain no credentials.
