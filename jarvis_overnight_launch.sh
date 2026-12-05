#!/data/data/com.termux/files/usr/bin/bash
set -e

mkdir -p ~/JARVIS/modules ~/JARVIS/data ~/JARVIS/builds/apk

printf "Enter your GitHub Token: "
read -rs GITHUB_TOKEN
echo ""

GITHUB_TOKEN="$(printf '%s' "$GITHUB_TOKEN" | tr -cd '\40-\176' | xargs)"
if [ -z "$GITHUB_TOKEN" ]; then
  echo "Token empty! Cancelled."
  exit 1
fi

export GITHUB_TOKEN
echo "$GITHUB_TOKEN" > ~/JARVIS/data/.gh_token
chmod 600 ~/JARVIS/data/.gh_token

HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "User-Agent: JARVIS-Max-Auto" \
  https://api.github.com/user)

echo "GitHub Auth Status: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "Invalid/Expired Token (HTTP $HTTP_CODE). Fix token and run again."
  exit 1
fi

pkill -f "jarvis_max_auto.py" 2>/dev/null || true
nohup python3 ~/JARVIS/modules/jarvis_max_auto.py > ~/JARVIS/data/jarvis_max.log 2>&1 &
PID=$!
echo "JARVIS Max Auto started in background! PID: $PID"
echo "Check status anytime: cat ~/JARVIS/data/jarvis_max_run.json"
