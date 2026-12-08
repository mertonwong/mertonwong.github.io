# Restoring /workspace/invest after a box reset

Branch `invest-src-backup` of github.com/mertonwong/mertonwong.github.io holds `invest_src/`, a copy of the
authoritative source pushed by `publish_pages.sh` on every publish (watchlist incl. alert-dedupe fields,
analysis, scripts, dashboard source, market status files, daily, logs/entries.jsonl, ui_order.json,
skills_mirror, reflections, publish_pages.sh). This branch is not the Pages source and is never served as the site.
Note: the repo is public, so this branch is publicly readable on GitHub.

1. `touch /workspace/invest/.RESTORE_LOCK` (publish_pages.sh exits without publishing while it exists).
2. Clone (auth like publish_pages.sh; never print the token):
   `git clone --single-branch --branch invest-src-backup https://github.com/mertonwong/mertonwong.github.io.git /workspace/pages-src-backup`
3. Copy back: `cp -a /workspace/pages-src-backup/invest_src/. /workspace/invest/`
   (python venv is not backed up: `cd /workspace/invest && python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements-fundamentals.txt`).
4. If the live site (main:invest/api) is newer than the backup's last commit, merge the live api JSON on top
   (targets/verdicts/updates/analysis_markdown/daily/logs) — see /workspace/restore_1208/restore.py for the 2026-12-08 procedure.
5. Build without pushing (`python3 scripts/publish_pages.py --out /tmp/check/invest`), diff against live, run `scripts/method_scan.py`,
   then `rm /workspace/invest/.RESTORE_LOCK` and `bash publish_pages.sh`.
