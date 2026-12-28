#!/usr/bin/env bash
# agent.sh <prompt> <ep> <max turns>: one Claude session (subscription) that may only read, edit scenes/<ep>/ and run tools.mjs.
set -euo pipefail
name=$1; ep=$2; turns=$3
: "${CLAUDE_CODE_OAUTH_TOKEN:?Claude subscription login missing}"
export BASH_DEFAULT_TIMEOUT_MS=1500000 BASH_MAX_TIMEOUT_MS=1800000
unset ANTHROPIC_API_KEY GITHUB_TOKEN GH_TOKEN || true
if (cd ../.. && python3 -I pipeline/cooldown.py active); then echo "::error::Claude usage limit cooldown is open. Not started."; exit 3; fi
[[ $ep =~ ^[a-z0-9]+$ ]]; log="$RUNNER_TEMP/$name.jsonl"
sed "s/@EP@/$ep/g" "prompts/$name.md" | timeout 7200 claude -p --model opus --max-turns "$turns" --strict-mcp-config --setting-sources "" --output-format stream-json --verbose \
  --tools "Read,Glob,Grep,Edit,Write,Bash" --allowedTools "Read" "Glob" "Grep" "Edit(scenes/$ep/**)" "Write(scenes/$ep/**)" "Bash(node tools.mjs $ep:*)" \
  --disallowedTools "Read(//proc/**)" "Read(//home/runner/.claude/**)" "Edit(scenes/$ep/look/check.json)" > "$log" || true
python3 -I - "$log" <<'P'
import json,sys
last=None; tools={}
for l in open(sys.argv[1],encoding='utf-8'):
    try: d=json.loads(l)
    except ValueError: continue
    if d.get('type')=='assistant':
        for c in d['message'].get('content',[]):
            if c.get('type')=='tool_use':
                k=c['name']+(' '+' '.join(c['input'].get('command','').split()[2:4]) if c['name']=='Bash' else ''); tools[k]=tools.get(k,0)+1
    if d.get('type')=='result': last=d
if not last: sys.exit('::error::no result from Claude')
print('turns',last.get('num_turns'),'minutes',round(last.get('duration_ms',0)/60000,1),'tokens out',(last.get('usage') or {}).get('output_tokens'),'denied',len(last.get('permission_denials') or []))
u=last.get('usage') or {}
print('USAGE',json.dumps({k:v for k,v in u.items() if isinstance(v,int)}),'API-price equivalent, not billed: $',round(last.get('total_cost_usd') or 0,2))
print(tools); print((last.get('result') or '')[:1800])
if last.get('is_error') and last.get('subtype')!='error_max_turns': sys.exit('::error::Claude stopped: '+str(last.get('result'))[:200])
P
