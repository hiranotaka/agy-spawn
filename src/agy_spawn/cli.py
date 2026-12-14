import argparse
import json
import os
import subprocess
import sys
import urllib.request

SERVICE = "product.v1.ConversationService"
PARENT_PREFIX = "parent:"


def self_id() -> str:
    return os.environ["ANTIGRAVITY_CONVERSATION_ID"]


def rpc(method: str, payload: dict) -> dict:
    url = f"http://{os.environ['ANTIGRAVITY_LS_ADDRESS']}/{SERVICE}/{method}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": os.environ["ANTIGRAVITY_CSRF_TOKEN"],
        },
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def set_archived(conv_id: str, archived: bool) -> dict:
    return rpc(
        "UpdateConversation",
        {"conversationId": conv_id, "annotations": {"archived": archived}},
    )


def get_parent_id(cid: str) -> str | None:
    conv = rpc("GetConversation", {"conversationId": cid})
    tags = conv["metadata"].get("tags", [])
    return next(
        (t.removeprefix(PARENT_PREFIX) for t in tags if t.startswith(PARENT_PREFIX)),
        None,
    )


def send(conv_id: str, message: str) -> None:
    if not message:
        sys.exit("message must not be empty")
    set_archived(conv_id, False)
    subprocess.run(["agentapi", "send-message", conv_id, message], check=True)


def cmd_spawn() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("title")
    p.add_argument("prompt", nargs="?")
    p.add_argument("--tag", action="append", default=[])
    p.add_argument("--model")
    args = p.parse_args()

    payload: dict = {
        "title": args.title,
        "tags": [f"{PARENT_PREFIX}{self_id()}", *args.tag],
    }
    if args.model:
        payload["model"] = args.model
    # Always inherit the caller's project; cross-project messaging is not supported.
    if project := os.environ.get("ANTIGRAVITY_PROJECT_ID"):
        payload["projectId"] = project
    prompt = args.prompt if args.prompt is not None else sys.stdin.read()
    if prompt:
        payload["prompt"] = [{"text": prompt}]

    res = rpc("CreateConversation", payload)
    print(res["conversation"]["id"])


def cmd_send() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("conversation_id")
    p.add_argument("message", nargs="?")
    args = p.parse_args()

    target = args.conversation_id
    if target == "parent":
        target = get_parent_id(self_id())
        if not target:
            sys.exit("no parent conversation")
    msg = args.message if args.message is not None else sys.stdin.read()
    send(target, msg)


def cmd_yield() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("message", nargs="?")
    args = p.parse_args()

    cid = self_id()
    parent_id = get_parent_id(cid)
    if parent_id:
        msg = args.message if args.message is not None else sys.stdin.read()
        send(parent_id, msg)
    set_archived(cid, True)
