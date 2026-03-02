---
name: ship-loop
description: Team-5 implement + UltraQA-style fix loop + Codex read-only recheck (JSONL events visible) until PASS.
argument-hint: "[base_branch=main] [max_rounds=3]"
disable-model-invocation: false
allowed-tools: Read,Write,Edit,MultiEdit,Glob,Grep,LS,Bash(git *),Bash(codex *),Bash(python3 *)
---

# ship-loop

## Goal
把用户提供的“结构化需求（SoT）”落地为可验收结果，并通过 Codex 只读复核门禁。最多循环 `$2` 轮（默认3）。

## Output layout
.gate/${CLAUDE_SESSION_ID}/
- 00_requirements.md
- iter_01/ ... iter_N/
  - claude_team_evidence.md
  - ultraqa_report.md
  - codex_review.md
  - codex_review.json
  - events.jsonl
  - fix_request.md (if needed)
- FINAL.md

## Rules
- Codex 必须使用 read-only sandbox + `--json` 事件流（运行时可见 + 落盘）。
- Codex 默认使用你本机 codex 的默认模型（不强制 --model）。
- 若 verdict=NEEDS_FIXES：生成 fix_request.md，下一轮把它当作 REQUIRED。

## Steps
1) base_branch = `$1` (default: main)
2) max_rounds = `$2` (default: 3)

3) Create `.gate/${CLAUDE_SESSION_ID}` and write SoT:
   - Write `.gate/${CLAUDE_SESSION_ID}/00_requirements.md` with user provided requirements (verbatim)

4) For iter=1..max_rounds:
   A) Team-5 implement (你负责把任务拆成5个并行子任务执行，避免文件编辑冲突)
      - Write evidence to `.gate/.../iter_${iter}/claude_team_evidence.md`

   B) UltraQA-style fix loop
      - Run best-effort verification commands; fix; rerun
      - Write `.gate/.../iter_${iter}/ultraqa_report.md` (commands, exit codes, fixes, rerun results)

   C) Codex recheck (events visible)
      - Run:
        `bash ~/.claude/skills/ship-loop/scripts/run_codex_recheck.sh "${CLAUDE_SESSION_ID}" "${base_branch}" "$(printf "%02d" ${iter})"`
      - Parse verdict from `.gate/.../iter_${iter}/codex_review.json`

   D) If PASS:
      - Copy iter codex_review.md to `.gate/.../FINAL.md`
      - Print FINAL_STATUS: PASS + REPORT_PATH + COPY_PASTE_BLOCK (cat FINAL.md)
      - Stop

   E) If NEEDS_FIXES:
      - Create fix_request.md with only blocking issues and loop next iter

5) If exhausted:
   - Print FINAL_STATUS: NEEDS_WORK and point to last blocking issues and artifacts
