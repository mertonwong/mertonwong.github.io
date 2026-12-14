#!/bin/bash
if [ -f /workspace/invest/.RESTORE_LOCK ]; then echo "publish_pages: BLOCKED — box restore in progress (/workspace/invest/.RESTORE_LOCK); not publishing stale data"; exit 0; fi
# Build static dashboard and publish to GitHub Pages:
#   https://mertonwong.github.io/invest/   (repo mertonwong/mertonwong.github.io, branch main, dir invest/)
# Only the invest/ subdirectory is touched; the root site (每日资讯) and README are left alone.
# No-op (exit 0) when nothing changed; nonzero on any failure.
# Auth: env GITHUB_PAGES_TOKEN via an inline credential helper. The token is never
# written to disk, .git/config, or output.
#
# Safety (added 2026-12-08 after a box reset rolled /workspace/invest back to an 11/30 snapshot):
#   before building, compare local data with the LIVE site (origin/main invest/api) and refuse to
#   publish (print "publish_pages: BLOCKED ...", exit 5) if
#     - any ticker on the live site has no local watchlist/<T>.json
#       (intentional removal: PUBLISH_ALLOW_REMOVE="T1,T2" bash publish_pages.sh)
#     - the newest local daily/YYYY-MM-DD.md is older than the live 今日总结 date
#     - the newest local log entry (logs/entries.jsonl) is older than the newest live log entry
#   Restore from the off-box backup branch instead (see RESTORE.md on branch invest-src-backup).
# Off-box backup: after every publish (or no-op) the authoritative source is pushed to branch
#   invest-src-backup (dir invest_src/) of the same repo (since 2026-12-14 also logs/routine_debug/*.jsonl minus events.jsonl, so run-count audits survive box resets). That branch is not the Pages source,
#   so it is never served and never rebuilds the site. Backup failure only warns.
set -euo pipefail
REPO_URL="https://github.com/mertonwong/mertonwong.github.io.git"
REPO=/workspace/pages-repo
BUILD=/workspace/pages-build/invest
SUB=invest
INVEST=/workspace/invest
BK=/workspace/pages-src-backup
BK_BRANCH=invest-src-backup

scrub() { sed -E 's/(github_pat_|ghp_|gho_|ghs_)[A-Za-z0-9_]+/[REDACTED]/g; s#x-access-token:[^@]*@#x-access-token:[REDACTED]@#g'; }
if [ -z "${GITHUB_PAGES_TOKEN:-}" ]; then echo "publish_pages: GITHUB_PAGES_TOKEN not set" >&2; exit 2; fi
CRED='!f() { echo username=x-access-token; echo "password=$GITHUB_PAGES_TOKEN"; }; f'
g() { git -C "$REPO" -c credential.helper= -c "credential.helper=$CRED" "$@" 2>&1 | scrub; return "${PIPESTATUS[0]}"; }
gb() { git -C "$BK" -c credential.helper= -c "credential.helper=$CRED" "$@" 2>&1 | scrub; return "${PIPESTATUS[0]}"; }

backup_src() {
  # Push the authoritative source to $BK_BRANCH:invest_src/ (best effort).
  set +e
  if [ ! -d "$BK/.git" ]; then
    rm -rf "$BK"
    if git -c credential.helper= -c "credential.helper=$CRED" ls-remote --exit-code --heads "$REPO_URL" "$BK_BRANCH" >/dev/null 2>&1; then
      git -c credential.helper= -c "credential.helper=$CRED" clone -q --single-branch --branch "$BK_BRANCH" "$REPO_URL" "$BK" 2>&1 | scrub
    else
      mkdir -p "$BK" && git -C "$BK" init -q && git -C "$BK" checkout -q --orphan "$BK_BRANCH" && git -C "$BK" remote add origin "$REPO_URL"
    fi
  fi
  git -C "$BK" config user.name "investbot"; git -C "$BK" config user.email "investbot@users.noreply.github.com"
  git -C "$BK" remote set-url origin "$REPO_URL"
  if gb ls-remote --exit-code --heads origin "$BK_BRANCH" >/dev/null 2>&1; then
    gb fetch -q origin "$BK_BRANCH" && gb reset -q --hard "origin/$BK_BRANCH"
  fi
  rm -rf "$BK/invest_src" && mkdir -p "$BK/invest_src"
  ( cd "$INVEST" && tar -cf - --exclude='__pycache__' --exclude='*.tmp' --exclude='*.pdf' --exclude='.*' \
      --exclude='dashboard/SYNC_TO_MAC.md' --exclude='logs/routine_debug/events.jsonl' \
      watchlist analysis scripts dashboard market daily reflections skills_mirror \
      ui_order.json TEMPLATE.json publish_pages.sh logs/entries.jsonl logs/routine_debug logs/SKILL.md.slim-20261018 2>/dev/null ) \
    | tar -C "$BK/invest_src" -xf -
  cp "$INVEST/RESTORE_FROM_BACKUP.md" "$BK/RESTORE.md" 2>/dev/null
  gb add -A -- invest_src RESTORE.md >/dev/null
  if git -C "$BK" diff --cached --quiet 2>/dev/null && git -C "$BK" rev-parse -q --verify HEAD >/dev/null; then
    echo "publish_pages: backup unchanged ($BK_BRANCH)"
  else
    gb commit -q -m "invest source backup $(TZ=America/Los_Angeles date '+%Y-%m-%d %H:%M PT')"
    if gb push -q origin "HEAD:$BK_BRANCH"; then
      echo "publish_pages: backup pushed $(git -C "$BK" rev-parse --short HEAD) → branch $BK_BRANCH (invest_src/)"
    else
      echo "publish_pages: WARNING backup push failed (branch $BK_BRANCH)" >&2
    fi
  fi
  set -e
}

if [ ! -d "$REPO/.git" ]; then
  rm -rf "$REPO"
  git -c credential.helper= -c "credential.helper=$CRED" clone -q "$REPO_URL" "$REPO" 2>&1 | scrub
  [ "${PIPESTATUS[0]}" -eq 0 ] || { echo "publish_pages: clone failed" >&2; exit 3; }
fi
git -C "$REPO" config user.name "investbot"
git -C "$REPO" config user.email "investbot@users.noreply.github.com"
git -C "$REPO" remote set-url origin "$REPO_URL"   # never keep a token in config

# ---- safety check vs the live site (before building anything)
g fetch -q origin main
if ! git -C "$REPO" show origin/main:$SUB/api/overview.json > /tmp/publish_live_overview.json 2>/dev/null; then
  echo "publish_pages: note — live overview not found; skipping safety check (first publish?)"
else
  git -C "$REPO" show origin/main:$SUB/api/logs.json > /tmp/publish_live_logs.json 2>/dev/null || echo '{"logs":[]}' > /tmp/publish_live_logs.json
  if ! python3 - "$INVEST" <<'PY'
import glob, json, os, sys
inv = sys.argv[1]
live = json.load(open("/tmp/publish_live_overview.json", encoding="utf-8"))
allow = {x.strip().upper() for x in os.environ.get("PUBLISH_ALLOW_REMOVE", "").split(",") if x.strip()}
local = {os.path.basename(f)[:-5].upper() for f in glob.glob(f"{inv}/watchlist/*.json")}
missing = [t["ticker"] for t in live.get("tickers", []) if str(t["ticker"]).upper() not in local and str(t["ticker"]).upper() not in allow]
live_day = (live.get("daily_summary") or {}).get("date") or ""
days = sorted(os.path.basename(f)[:-3] for f in glob.glob(f"{inv}/daily/????-??-??.md"))
local_day = days[-1] if days else ""
logs = json.load(open("/tmp/publish_live_logs.json", encoding="utf-8")).get("logs") or []
live_log = max((str(e.get("ts") or "")[:19] for e in logs), default="")
local_log = ""
try:
    for line in open(f"{inv}/logs/entries.jsonl", encoding="utf-8"):
        line = line.strip()
        if line:
            try: local_log = max(local_log, str(json.loads(line).get("ts") or "")[:19])
            except ValueError: pass
except OSError:
    pass
why = []
if missing: why.append(f"live tickers missing locally: {','.join(missing)}")
if live_day and local_day < live_day: why.append(f"local daily {local_day or 'none'} older than live {live_day}")
if live_log and local_log < live_log: why.append(f"local newest log {local_log or 'none'} older than live {live_log}")
if why:
    print("publish_pages: BLOCKED — local /workspace/invest looks older than the live dashboard (" + "; ".join(why) +
          "). Not publishing. Restore from branch invest-src-backup (RESTORE.md) or the live api first.")
    sys.exit(5)
PY
  then exit 5; fi
fi

python3 "$INVEST/scripts/publish_pages.py" --out "$BUILD"

attempt=0
while :; do
  attempt=$((attempt+1))
  g fetch -q origin main
  g reset -q --hard origin/main
  rm -rf "${REPO:?}/$SUB"
  cp -a "$BUILD" "$REPO/$SUB"
  [ -f "$REPO/.nojekyll" ] || touch "$REPO/.nojekyll"
  g add -A -- "$SUB" .nojekyll
  if git -C "$REPO" diff --cached --quiet; then
    echo "publish_pages: no changes"; backup_src; exit 0
  fi
  g commit -q -m "dashboard update $(TZ=America/Los_Angeles date '+%Y-%m-%d %H:%M PT')"
  if g push -q origin HEAD:main; then
    echo "publish_pages: pushed $(git -C "$REPO" rev-parse --short HEAD) → https://mertonwong.github.io/$SUB/"
    backup_src
    exit 0
  fi
  [ "$attempt" -ge 3 ] && { echo "publish_pages: push failed after $attempt attempts" >&2; exit 4; }
  sleep $((attempt*5))
done
