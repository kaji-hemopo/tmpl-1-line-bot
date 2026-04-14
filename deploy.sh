#!/usr/bin/env bash
# deploy.sh — TMPL-1 LINE Bot ワンコマンドデプロイ
# Usage: ./deploy.sh [railway|render|neocities|docker]
#─────────────────────────────────────────────────────────────────────────────
set -e

PLATFORM="${1:-railway}"

# ── Check env ────────────────────────────────────────────────────────────────
check_env() {
  echo "🔍 Checking environment..."
  MISSING=()
  [[ -z "$LINE_CHANNEL_ACCESS_TOKEN" ]] && MISSING+=("LINE_CHANNEL_ACCESS_TOKEN")
  [[ -z "$LINE_CHANNEL_SECRET" ]]       && MISSING+=("LINE_CHANNEL_SECRET")
  [[ -z "$OPENAI_API_KEY" ]]            && MISSING+=("OPENAI_API_KEY")

  if ((${#MISSING[@]} > 0)); then
    echo "❌ Missing env vars: ${MISSING[*]}"
    echo "   Set them in your platform's env var config."
    echo "   Then re-run: ./deploy.sh $PLATFORM"
    exit 1
  fi
  echo "✅ All required env vars present"
}

# ── Railway ───────────────────────────────────────────────────────────────────
deploy_railway() {
  echo "🚄 Deploying to Railway..."
  check_env

  # Check railway CLI
  if ! command -v railway &>/dev/null; then
    echo "Installing Railway CLI..."
    npm install -g @railway/cli
  fi

  railway login
  railway init --service tmpl-1-line-bot
  railway add --variable LINE_CHANNEL_ACCESS_TOKEN
  railway add --variable LINE_CHANNEL_SECRET
  railway add --variable OPENAI_API_KEY
  railway add --variable FIREBASE_CREDENTIALS_JSON
  railway up

  echo ""
  echo "✅ Deployed to Railway!"
  echo "   Set your LINE webhook to: https://tmpl-1-line-bot.up.railway.app/webhook"
}

# ── Render ────────────────────────────────────────────────────────────────────
deploy_render() {
  echo "🎨 Deploying to Render..."
  check_env

  curl -s https://api.render.com/v1/blueprints \
    -H "Authorization: Bearer $RENDER_API_KEY" \
    -d @- << 'EOF' || true
{
  "serviceName": "tmpl-1-line-bot",
  "owner": "",
  "region": "asiaPacific",
  "runtime": "docker",
  "dockerfilePath": "./Dockerfile",
  "envVars": [
    { "key": "LINE_CHANNEL_ACCESS_TOKEN", "value": "" },
    { "key": "LINE_CHANNEL_SECRET", "value": "" },
    { "key": "OPENAI_API_KEY", "value": "" },
    { "key": "FIREBASE_CREDENTIALS_JSON", "value": "" }
  ]
}
EOF
  echo "   Open https://dashboard.render.com → create Blueprint from this repo"
}

# ── Neocities (static host — needs separate backend) ─────────────────────────
deploy_neocities() {
  echo "🏠 Neocities deploy — LIFF static pages only"
  echo "   1. Push liff_app/ to your Neocities site"
  echo "   2. Note your LIFF URL: https://YOURSITE.neocities.org/index.html"
  echo "   3. Add LIFF URL in LINE Console → LIFF tab"
  echo "   4. Deploy backend separately (Railway/Render):"
  echo "      railway up"
  echo ""
  echo "💡 Use this for the LIFF frontend only. Backend goes to Railway."
}

# ── Docker local / VPS ────────────────────────────────────────────────────────
deploy_docker() {
  echo "🐳 Building Docker image..."
  check_env

  docker build -t tmpl-1-line-bot:latest .

  echo ""
  echo "Run locally:"
  echo "  docker run -p 8000:8000 \\
    -e LINE_CHANNEL_ACCESS_TOKEN=\"\$LINE_CHANNEL_ACCESS_TOKEN\" \\
    -e LINE_CHANNEL_SECRET=\"\$LINE_CHANNEL_SECRET\" \\
    -e OPENAI_API_KEY=\"\$OPENAI_API_KEY\" \\
    tmpl-1-line-bot:latest"

  echo ""
  echo "Deploy to VPS:"
  echo "  scp Dockerfile docker-compose.yml your-server:/app/"
  echo "  ssh your-server 'cd /app && docker-compose up -d'"
}

# ── Help / detect ─────────────────────────────────────────────────────────────
show_help() {
  echo "TMPL-1 LINE Bot — Deploy Script"
  echo ""
  echo "Usage: ./deploy.sh <platform>"
  echo ""
  echo "Platforms:"
  echo "  railway   Railway.app (recommended — free tier available)"
  echo "  render    Render.com"
  echo "  neocities Neocities static hosting (LIFF pages only)"
  echo "  docker    Build Docker image for self-hosted VPS"
  echo ""
  echo "Required env vars (set in platform dashboard):"
  echo "  LINE_CHANNEL_ACCESS_TOKEN"
  echo "  LINE_CHANNEL_SECRET"
  echo "  OPENAI_API_KEY"
  echo "  FIREBASE_CREDENTIALS_JSON   (optional — omit to disable user state)"
  echo ""
  echo "LINE Webhook URL (set in LINE Console after deploy):"
  echo "  https://YOUR_APP.railway.app/webhook"
}

# ── Main ──────────────────────────────────────────────────────────────────────
case "$PLATFORM" in
  railway)   deploy_railway ;;
  render)    deploy_render ;;
  neocities) deploy_neocities ;;
  docker)    deploy_docker ;;
  help|--h|-h) show_help ;;
  *)
    echo "Unknown platform: $PLATFORM"
    echo ""
    show_help
    exit 1
    ;;
esac
