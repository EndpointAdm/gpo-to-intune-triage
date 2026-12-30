#!/usr/bin/env python3
"""Offline GPMC Group Policy report XML -> Intune migration triage.

Heuristic only. This is NOT Microsoft Group Policy Analytics and makes no
tenant calls. Buckets are a starting point for human per-setting decisions.
"""
import argparse, csv, sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Keyword heuristics: (bucket, suggested route)
RULES = [
    (("logon script", "logoff script", "startup script", "shutdown script"),
     "Needs alternative", "Platform script / remediation — review security and timing"),
    (("drive map", "mapped drive", "printer", "folder redirection"),
     "Needs alternative", "No direct MDM twin for many cases — design replacement, do not copy blindly"),
    (("password", "account lockout", "firewall", "bitlocker", "windows update",
      "screen lock", "inactivity", "removable", "usb", "defender", "antivirus"),
     "Likely supported", "Check Settings Catalog / Endpoint Security first"),
    (("registry", "admx", "administrative template"),
     "Review", "Settings Catalog or ADMX ingestion — verify per setting"),
    (("software installation", "assigned application"),
     "Needs alternative", "Win32 app packaging in Intune"),
]

def local(tag): return tag.rsplit("}", 1)[-1]

def child_text(elem, names):
    for child in elem.iter():
        if local(child.tag) in names and child.text and child.text.strip():
            return child.text.strip()
    return ""

def classify(name, category):
    hay = f"{name} {category}".lower()
    for keywords, bucket, route in RULES:
        if any(k in hay for k in keywords):
            return bucket, route
    return "Unknown — review", "Verify in Settings Catalog / Group Policy Analytics"

def parse_report(path):
    root = ET.parse(path).getroot()
    rows, seen = [], set()
    # GPMC reports use Policy elements under ExtensionData; also accept Setting.
    for elem in root.iter():
        if local(elem.tag) not in ("Policy", "Setting"):
            continue
        name = (elem.get("name") or elem.get("Name")
                or child_text(elem, {"Name", "SettingName", "PolicyName"}))
        if not name:
            continue
        category = (elem.get("category") or elem.get("Category")
                    or child_text(elem, {"Category", "CategoryPath", "Path"}))
        state = elem.get("state") or elem.get("State") or child_text(elem, {"State", "Value", "SettingValue"})
        # Scope: nearest ancestor name is hard without parent map; use element attr or blank.
        scope = elem.get("scope") or elem.get("Scope") or ""
        key = (name, category, state, scope)
        if key in seen:
            continue
        seen.add(key)
        bucket, route = classify(name, category)
        rows.append({"setting": name, "category": category, "state": state,
                     "scope": scope, "heuristic_bucket": bucket,
                     "suggested_route": route, "decision": "",
                     "owner": "", "pilot_evidence": ""})
    return rows

FIELDS = ["setting", "category", "state", "scope", "heuristic_bucket",
          "suggested_route", "decision", "owner", "pilot_evidence"]

def write_csv(rows, out):
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)

def write_md(rows, out):
    lines = ["# Group Policy to Intune triage (heuristic, offline)", "",
             "> Buckets are keyword heuristics, NOT Microsoft Group Policy Analytics.",
             "> Verify every setting before migrating. Pilot ring first.", "",
             "| Setting | Category | State | Heuristic bucket | Suggested route | Decision |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        esc = lambda s: str(s).replace("|", "\\|")
        lines.append(f"| {esc(r['setting'])} | {esc(r['category'])} | {esc(r['state'])} | "
                     f"{esc(r['heuristic_bucket'])} | {esc(r['suggested_route'])} |  |")
    counts = {}
    for r in rows: counts[r["heuristic_bucket"]] = counts.get(r["heuristic_bucket"], 0) + 1
    lines += ["", "## Summary", ""] + [f"- {k}: {v}" for k, v in sorted(counts.items())]
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")

def main(argv=None):
    p = argparse.ArgumentParser(description="Offline GPMC XML to Intune triage (heuristic).")
    p.add_argument("report", help="GPMC report XML export")
    p.add_argument("--csv", default="triage.csv")
    p.add_argument("--md", default="triage.md")
    a = p.parse_args(argv)
    try:
        rows = parse_report(a.report)
    except (ET.ParseError, OSError) as exc:
        print(f"error: cannot parse {a.report}: {exc}", file=sys.stderr); return 2
    if not rows:
        print("warning: no Policy/Setting elements found — check this is a GPMC report XML", file=sys.stderr)
    write_csv(rows, a.csv); write_md(rows, a.md)
    print(f"{len(rows)} settings -> {a.csv}, {a.md} (heuristic only; verify per setting)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
