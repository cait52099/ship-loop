#!/usr/bin/env bash
set -euo pipefail

SESSION_ID="${1:?session_id}"
BASE_BRANCH="${2:-main}"
ITER="${3:?iter}"

ROOT_DIR=".gate/${SESSION_ID}/iter_${ITER}"
mkdir -p "${ROOT_DIR}"

SCHEMA="$HOME/.claude/skills/ship-loop/schemas/review.schema.json"
OUT_JSON="${ROOT_DIR}/codex_review.json"
EVENTS_JSONL="${ROOT_DIR}/events.jsonl"
OUT_MD="${ROOT_DIR}/codex_review.md"

REQ_FILE=".gate/${SESSION_ID}/00_requirements.md"
ULTRAQA_FILE="${ROOT_DIR}/ultraqa_report.md"

PROMPT="$(cat <<'P'
You are a strict rechecker. Verify the implementation against the original requirements.
Constraints:
- DO NOT modify any files.
- Use read-only inspection and git diff reasoning.
- Output MUST be valid JSON matching the provided JSON Schema.
Verdict rules:
- PASS only if all acceptance criteria are met or clearly satisfied by evidence.
P
)"

echo "=== [Codex Recheck] iter=${ITER} base=${BASE_BRANCH} (events visible) ==="

codex exec \
  --json \
  --sandbox read-only \
  --output-schema "${SCHEMA}" \
  --output-last-message "${OUT_JSON}" \
  -c "base_branch=${BASE_BRANCH}" \
  - <<EOF_PROMPT \
  | tee "${EVENTS_JSONL}" \
  | python3 -u "$HOME/.claude/skills/ship-loop/scripts/pretty_codex_events.py"
${PROMPT}

BASE_BRANCH: ${BASE_BRANCH}

ORIGINAL REQUIREMENTS (SoT):
$(sed -n '1,260p' "${REQ_FILE}" 2>/dev/null || echo "[missing requirements file]")

ULTRAQA REPORT (latest):
$(sed -n '1,260p' "${ULTRAQA_FILE}" 2>/dev/null || echo "[missing ultraqa report]")

Now recheck the workspace state and diffs against the requirements and produce a strict verdict.
EOF_PROMPT

python3 "$HOME/.claude/skills/ship-loop/scripts/render_review.py" "${OUT_JSON}" >/dev/null
mv "${OUT_JSON%.json}.md" "${OUT_MD}"

echo "${OUT_MD}"
