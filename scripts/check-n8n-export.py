#!/usr/bin/env python3
"""Fail if an n8n workflow export contains hardcoded secrets or pinned data.

Usage:
    python3 scripts/check-n8n-export.py n8n/workflows/*.json
    python3 scripts/check-n8n-export.py --baseline scripts/n8n-export-baseline.txt n8n/workflows/*.json
    python3 scripts/check-n8n-export.py --write-baseline scripts/n8n-export-baseline.txt n8n/workflows/*.json

Only node `parameters` are scanned: credential references (id + name) live outside
them, so a Webhook node set to Header Auth passes. Findings listed in the baseline
are known legacy hits (pre-rotation) and are reported but don't fail the run;
anything new fails. Delete baseline lines as workflows are fixed.

Never prints matched values, only file, node and rule.
"""
import argparse
import json
import re
import sys
from pathlib import Path

RULES = [
    (re.compile(r"(?i)x-norr-(?:token|gateway-key|secret)"), "x-norr header set or compared in node parameters"),
    (re.compile(r"hooks\.slack\.com/services/T[0-9A-Z]+/"), "Slack webhook URL"),
    (re.compile(r"hmac\([^,]+,\s*'[^'{]{16,}'"), "literal HMAC key"),
    (re.compile(r"(?i)const\s+(?:NORR_)?TOKEN\s*=\s*['\"`]"), "token constant in Code node"),
    (re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"), "Anthropic API key"),
    (re.compile(r"SG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}"), "SendGrid API key"),
    (re.compile(r"AIza[0-9A-Za-z_\-]{35}"), "Google API key"),
]


def scan(path: Path) -> list[str]:
    try:
        wf = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as e:
        return [f"{path} :: <file>: unreadable ({e.__class__.__name__})"]
    if not isinstance(wf, dict):
        return []
    hits = []
    if wf.get("pinData"):
        hits.append(f"{path} :: <workflow>: non-empty pinData (may contain real lead data)")
    for node in wf.get("nodes", []):
        blob = json.dumps(node.get("parameters", {}))
        for rx, why in RULES:
            if rx.search(blob):
                hits.append(f"{path} :: {node.get('name', '?')}: {why}")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("--write-baseline", type=Path)
    args = ap.parse_args()

    hits = [h for f in args.files if f.endswith(".json") for h in scan(Path(f))]

    if args.write_baseline:
        args.write_baseline.write_text("".join(h + "\n" for h in sorted(set(hits))))
        print(f"wrote {len(set(hits))} baseline entries to {args.write_baseline}")
        return 0

    known = set()
    if args.baseline and args.baseline.exists():
        known = {l.strip() for l in args.baseline.read_text().splitlines() if l.strip() and not l.startswith("#")}

    new = [h for h in hits if h not in known]
    legacy = len(hits) - len(new)
    for h in new:
        print(f"FAIL {h}")
    if legacy:
        print(f"({legacy} known legacy finding(s) in baseline — fix and remove them during rotation)")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
