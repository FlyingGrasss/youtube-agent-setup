---
name: windows-mcp
description: "Operate the Windows desktop through the windows-mcp MCP server: windows, mouse and keyboard input, screenshots, and messaging apps such as WhatsApp Web. Use for any task that clicks, types, or reads the user's screen."
---

# Windows-MCP

## Control lifecycle

- Call `ControlStatus({ release: true })` at the end of every desktop task and say so. Never leave AI control active.
- Desktop settings live in `~/.windows-mcp/config.toml`; changes need a server reconnect.

## Speed

- Batch clicks, typing, waits, and verification screenshots into as few tool calls as possible.
- Keep waits at about one second or less. Do not pad steps with long sleeps.
- `Wait` takes integer seconds only. `Type` requires `loc` or `label`.

## Focus

- Check which window is focused before clicking coordinates: the user's terminal or another app may have stolen foreground focus. Switch with `App` first.
- Stray text typed into a terminal prompt: remove it with backspaces. Never press Enter to clear it.

## Messaging (WhatsApp Web and similar)

- Confirm the chat header matches the intended recipient before typing.
- Prefer the in-app search box over chat-list rows that sit near the taskbar.
- To share an existing message or image, forward it in-app. Downloading and re-uploading is a fallback only.
- Clear a leftover search query before typing a new one, or the two runs concatenate.

## Screenshots

- Screenshots are downscaled (`WINDOWS_MCP_SCREENSHOT_SCALE=0.75`), so read the reported coordinate scale and multiply image pixels before clicking. Never eyeball coordinates without checking that line.
- Capture a `region` instead of the full display when the target is known; it is ~4x cheaper and faster.
- Prefer `Snapshot` plus label-based clicks when you need exact UI targets; use screenshots for visual state only.

## Verification

- After sending, take a screenshot and confirm the message or attachment appears in the thread.
