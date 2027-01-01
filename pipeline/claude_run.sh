#!/usr/bin/env bash
# Pass only a confirmed subscription exhaustion to the isolated backup step.
set -euo pipefail
out=$1
: "${CLAUDE_CODE_OAUTH_TOKEN:?Claude subscription login missing}"
unset ANTHROPIC_API_KEY ANTHROPIC_API_KEY_BACKUP OPENAI_API_KEY
# A confirmed usage limit is still open (data/claude_cooldown.json): start no Claude, go straight to the backup path.
if python -I pipeline/cooldown.py active; then
  : > "$out"
  echo "quota=true" >> "${GITHUB_OUTPUT:-/dev/null}"
  echo "::warning::Claude usage limit cooldown is open. Claude not started."
  exit 0
fi
rc=0
prompt=$3
if [[ "${out##*/}" == claude_create.jsonl ]]; then
  if current=$(printf '%s' "$prompt" | python -I pipeline/creative_guidance.py --stdin); then
    prompt="$current"
  fi
fi
claude -p "$prompt" --dangerously-skip-permissions --max-turns "$2" \
  --output-format stream-json --verbose < /dev/null > "$out" || rc=$?
python -I pipeline/subscription.py classify "$out" "$rc"
