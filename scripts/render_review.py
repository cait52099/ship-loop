#!/usr/bin/env python3
import json, sys, pathlib

p = pathlib.Path(sys.argv[1])
data = json.loads(p.read_text(encoding="utf-8"))

def section(title): return f"\n## {title}\n"

md = []
md.append("# Codex Recheck Report\n")
md.append(f"- Verdict: **{data['verdict']}**\n")
md.append(section("Summary"))
md.append(data["summary"].strip() + "\n")

md.append(section("Blocking issues"))
if data["blocking_issues"]:
    for i, it in enumerate(data["blocking_issues"], 1):
        md.append(f"### B{i}. {it['title']}\n")
        md.append(it["details"].strip() + "\n")
        if it["files"]:
            md.append("Files:\n")
            for f in it["files"]:
                md.append(f"- `{f}`\n")
else:
    md.append("- None\n")

md.append(section("Non-blocking issues"))
if data["non_blocking_issues"]:
    for i, it in enumerate(data["non_blocking_issues"], 1):
        md.append(f"### N{i}. {it['title']}\n")
        md.append(it["details"].strip() + "\n")
        if it["files"]:
            md.append("Files:\n")
            for f in it["files"]:
                md.append(f"- `{f}`\n")
else:
    md.append("- None\n")

md.append(section("Suggested tests"))
if data["suggested_tests"]:
    for t in data["suggested_tests"]:
        md.append(f"- {t}\n")
else:
    md.append("- None\n")

md.append(section("Risk notes"))
if data["risk_notes"]:
    for r in data["risk_notes"]:
        md.append(f"- {r}\n")
else:
    md.append("- None\n")

out = p.with_suffix(".md")
out.write_text("".join(md), encoding="utf-8")
print(str(out))
