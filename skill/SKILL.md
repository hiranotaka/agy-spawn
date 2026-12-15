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
- Report to the parent (if any) and archive this conversation:
  ```bash
  agy-yield ["<message>"]
  ```

  Use when neither you nor the user has anything to do in this conversation for now, until someone wakes it with `agy-send`.

When omitted, `prompt` / `message` is read from stdin.
Only same-project conversations are supported; cross-project spawning and messaging are not supported.
