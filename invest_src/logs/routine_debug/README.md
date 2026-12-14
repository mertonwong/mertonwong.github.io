# Routine debug breadcrumbs

When a poll routine runs, it should log here via:
`python3 /workspace/invest/scripts/routine_debug_log.py …`

## How to debug “failed” tomorrow
1. Open `latest.json` and today’s `YYYY-MM-DD.jsonl`.
2. **UI failed + no `start` near that clock** → platform `Activity task failed` before the agent ran (prompt/logging cannot catch it). Note the UI timestamp and tell the user.
3. **`start` exists, no `ok`/`fail`** → agent started then died mid-run (OOM/kill/timeout). Diff timestamps.
4. **`fail` exists** → read `error` / `extra` / any traceback fields.

## Files
- `events.jsonl` — all events
- `YYYY-MM-DD.jsonl` — day slice
- `latest.json` — last event only
