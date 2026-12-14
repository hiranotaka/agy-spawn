---
name: agy-spawn
description: >-
  Spawn child conversations, send messages to conversations, or yield back to
  the parent conversation with agy-spawn, agy-send, and agy-yield.
---

# agy-spawn / agy-send / agy-yield

- Spawn a child conversation (auto-adds `parent:<self-id>` tag, prints new ID):
  ```bash
  agy-spawn "<title>" "<prompt>" [--tag <tag>]... [--model <model>]
  ```
- Send a message to a conversation, unarchiving it if needed (use `parent` for the parent conversation):
  ```bash
  agy-send <conversation-id|parent> "<message>"
  ```
- Yield back to the parent conversation and archive self (archives only if no parent).
  Call when the task is resolved or blocked by others:
  ```bash
  agy-yield ["<message>"]
  ```

  When the user's input or approval is needed, ask the user in this conversation instead.

When omitted, `prompt` / `message` is read from stdin.
Only same-project conversations are supported; cross-project spawning and messaging are not supported.
