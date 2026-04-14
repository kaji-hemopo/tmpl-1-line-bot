# TMPL-1 LINE Bot Template

GPT-powered LINE bot. Swap env vars → deploy → ship on any matching Lancers listing in minutes.

## What It Does

- **GPT Q&A** — Text messages → GPT-4o-mini → smart reply. Per-user conversation history.
- **Photo Vision** — LINE image → GPT-4o Vision → extracts text, describes products, parses receipts.
- **Rich Menu** — 4-button menu for common actions.
- **User State** — Firestore-backed per-user session context (optional).
- **FastAPI Webhook** — Production webhook handler with LINE signature verification.

## Files

```
TMPL-1_LINE_Bot/
├── main.py          # FastAPI + LINE webhook + routing
├── gpt_handler.py   # GPT Q&A with conversation memory
├── photo_handler.py # GPT-4o Vision for LINE images
├── rich_menu.py     # LINE rich menu manager
├── firestore_client.py  # (stub — enabled when FIREBASE_CREDENTIALS_JSON set)
├── requirements.txt
└── README.md
```

## Setup

### 1. Get LINE Credentials

Create a LINE Messaging API channel at https://console.line.me/
- Get `Channel Access Token` (long-lived)
- Set `Channel Secret`

### 2. Get OpenAI API Key

https://platform.openai.com/api-keys

### 3. Deploy

**Option A — Railway (recommended)**
```bash
railway init
railway variables set LINE_CHANNEL_ACCESS_TOKEN=xxx
railway variables set LINE_CHANNEL_SECRET=xxx
railway variables set OPENAI_API_KEY=sk-xxx
railway deploy
```

**Option B — Render**
```bash
# Create Web Service, set start command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

**Option C — VPS / Docker**
```bash
docker build -t tmpl1-line-bot .
docker run -d -p 8000:8000 \
  -e LINE_CHANNEL_ACCESS_TOKEN=xxx \
  -e LINE_CHANNEL_SECRET=xxx \
  -e OPENAI_API_KEY=sk-xxx \
  tmpl1-line-bot
```

### 4. Configure Webhook URL

In LINE Console → Messaging API → Webhook URL:
```
https://your-domain.com/webhook
```

Set auto-reply to **Disabled** (we handle replies in code).

### 5. (Optional) Rich Menu Setup

```bash
curl -X POST https://your-domain.com/richmenu/setup \
  -H "Authorization: Bearer YOUR_LINE_CHANNEL_ACCESS_TOKEN"
```

## Env Variables

| Variable | Required | Description |
|---|---|---|
| `LINE_CHANNEL_ACCESS_TOKEN` | ✅ | From LINE Console |
| `LINE_CHANNEL_SECRET` | ✅ | From LINE Console |
| `OPENAI_API_KEY` | ✅ | From OpenAI |
| `FIREBASE_CREDENTIALS_JSON` | ❌ | JSON string for Firestore user state |

## Customization

**Change GPT behavior**: Edit `gpt_handler.py` → `SYSTEM_PROMPT` or pass `system_override` per-user.

**Swap Vision prompt**: Edit `photo_handler.py` → `VISION_PROMPT` for domain-specific extraction.

**Add rich menu actions**: Edit `rich_menu.py` → `DEFAULT_MENU.areas`.

## Matched Job Patterns (Lancers)

These listing types map directly to this template:
- LINE Bot制作 (auto-reply, GPT, ordering)
- LINE bot + OpenAI integration
- LINE + 写真認識 / OCR
- LINE Bot保守・運用 (retainer potential)

## Price Anchor

| Config | Time to Deploy | Bid Range |
|---|---|---|
| Basic bot (text only) | 30 min | ¥30-50k |
| + GPT Q&A | 45 min | ¥50-80k |
| + Photo Vision | 1 hr | ¥80-120k |
| + Firestore + Rich Menu | 1.5 hr | ¥100-150k |

*Build once. Bid fast. Scale volume.*
