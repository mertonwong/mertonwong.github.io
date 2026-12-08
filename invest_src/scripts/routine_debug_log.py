#!/usr/bin/env python3
"""Append structured routine debug events for investbot polls.

Usage:
  python3 /workspace/invest/scripts/routine_debug_log.py start --routine "美股时段盯盘" [--extra '{"session":"us"}']
  python3 /workspace/invest/scripts/routine_debug_log.py ok --routine "美股时段盯盘" --run-id <id> [--extra '...']
  python3 /workspace/invest/scripts/routine_debug_log.py fail --routine "美股时段盯盘" --run-id <id> --error "..." [--extra '...']
  python3 /workspace/invest/scripts/routine_debug_log.py note --routine "美股时段盯盘" --message "mid-step" [--extra '...']

If UI shows failed but no matching start line exists for that clock → platform Activity task failed before agent ran.
"""
from __future__ import annotations

import argparse
import json
import os
import traceback
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
ROOT = Path("/workspace/invest/logs/routine_debug")
JSONL = ROOT / "events.jsonl"


def now_iso() -> str:
    return datetime.now(PT).isoformat(timespec="seconds")


def append(event: dict) -> Path:
    ROOT.mkdir(parents=True, exist_ok=True)
    day = datetime.now(PT).strftime("%Y-%m-%d")
    day_path = ROOT / f"{day}.jsonl"
    line = json.dumps(event, ensure_ascii=False)
    for path in (JSONL, day_path):
        with path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    latest = ROOT / "latest.json"
    latest.write_text(json.dumps(event, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return day_path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["start", "ok", "fail", "note"])
    ap.add_argument("--routine", required=True)
    ap.add_argument("--run-id", default="")
    ap.add_argument("--error", default="")
    ap.add_argument("--message", default="")
    ap.add_argument("--extra", default="")
    args = ap.parse_args()

    run_id = args.run_id or os.environ.get("INVEST_ROUTINE_RUN_ID") or ""
    if args.phase == "start" and not run_id:
        run_id = datetime.now(PT).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:8]

    extra = {}
    if args.extra.strip():
        try:
            extra = json.loads(args.extra)
        except Exception as e:
            extra = {"extra_parse_error": str(e), "extra_raw": args.extra[:500]}

    event = {
        "ts": now_iso(),
        "phase": args.phase,
        "routine": args.routine,
        "run_id": run_id,
        "pid": os.getpid(),
        "host": os.uname().nodename if hasattr(os, "uname") else "",
        "message": args.message or None,
        "error": args.error or None,
        "extra": extra or None,
    }
    if args.phase == "fail" and not args.error:
        event["error"] = "fail phase called without --error"
        event["traceback"] = traceback.format_stack()[-8:]

    path = append(event)
    # Machine-readable one-liner for the agent
    print(json.dumps({"ok": True, "run_id": run_id, "logged_to": str(path), "phase": args.phase}, ensure_ascii=False))


if __name__ == "__main__":
    main()
