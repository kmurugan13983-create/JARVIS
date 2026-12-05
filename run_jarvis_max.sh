#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO_NAME="உன்_REPO_பெயர்"

printf "Enter your GitHub Token: "
read -rs GITHUB_TOKEN
echo ""

GITHUB_TOKEN="$(printf '%s' "$GITHUB_TOKEN" | tr -cd '\40-\176' | xargs)"
if [ -z "$GITHUB_TOKEN" ]; then
  echo "Token empty! Cancelled."
  exit 1
fi

export GITHUB_TOKEN
printf '%s' "$GITHUB_TOKEN" > ~/JARVIS/data/.gh_token
chmod 600 ~/JARVIS/data/.gh_token

HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "User-Agent: JARVIS-Max-Auto" \
  https://api.github.com/user)

echo "GitHub Auth Status: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "Token invalid/expired (HTTP $HTTP_CODE)."
  exit 1
fi

cat << JSONEOF > ~/JARVIS/data/build_github_hub.json
{
  "github_username": "kmurugan13983-create",
  "github_repo": "$REPO_NAME",
  "workflows": {
    "apk": {
      "workflow_file": "build_apk.yml",
      "ref": "main"
    }
  }
}
JSONEOF

pkill -f "jarvis_max_auto.py" 2>/dev/null || true
nohup python3 ~/JARVIS/modules/jarvis_max_auto.py > ~/JARVIS/data/jarvis_max.log 2>&1 &
sleep 3
cat ~/JARVIS/data/jarvis_max_run.json
