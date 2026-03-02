#!/usr/bin/env python3
import json, sys

def emit(s: str):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        e = json.loads(line)
    except Exception:
        emit(line)
        continue

    t = e.get("type", "")
    if t in ("thread.started", "turn.started"):
        emit(f"[{t}]")
    elif t == "turn.completed":
        usage = e.get("usage") or {}
        emit(f"[turn.completed] usage={usage}")
    elif t.startswith("item."):
        item = e.get("item") or {}
        itype = item.get("type") or item.get("item_type") or ""
        cmd = item.get("command") or ""
        text = item.get("text") or ""
        if cmd:
            emit(f"[{t}] {itype} :: {cmd}")
        elif text:
            emit(f"[{t}] {itype} :: {text[:160]}")
        else:
            emit(f"[{t}] {itype}")
    elif t.startswith("error") or t.endswith(".error") or t == "turn.failed":
        emit(f"[{t}] {e}")
