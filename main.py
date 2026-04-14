"""
TMPL-1 LINE Bot — FastAPI + LINE Webhook + GPT Handlers
Replaces Saito's demo with real LINE SDK, GPT Q&A, Vision, Firestore.
Deploy: Railway / Render / VPS. Swap env vars → live.
"""
import os
import json
import logging
from typing import Optional

from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import uvicorn

from gpt_handler import GPTHandler
from photo_handler import PhotoHandler
from rich_menu import RichMenuManager

# LINE SDK
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent, TextMessage, ImageMessage,
    TextSendMessage, FlexSendMessage,
)

from firestore_client import init_firestore, save_user_state, get_user_state, db, HAS_FIREBASE


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ─── Config ──────────────────────────────────────────────────────────────────

LINE_CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "")
LINE_CHANNEL_SECRET = os.environ.get("LINE_CHANNEL_SECRET", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
FIREBASE_CRED_PATH = os.environ.get("FIREBASE_CREDENTIALS_JSON", "")


# ─── Init ─────────────────────────────────────────────────────────────────────

if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    logger.warning("LINE credentials not set — set LINE_CHANNEL_ACCESS_TOKEN and LINE_CHANNEL_SECRET")

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

gpt = GPTHandler(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
photo = PhotoHandler(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

app = FastAPI(title="TMPL-1 LINE Bot")


# ─── Firestore User State ─────────────────────────────────────────────────────
# Imported from firestore_client.py: init_firestore, save_user_state, get_user_state, db, HAS_FIREBASE
db, has_firestore = init_firestore(FIREBASE_CRED_PATH)


# ─── LINE Webhook ──────────────────────────────────────────────────────────────

@app.post("/webhook")
async def webhook(request: Request):
    signature = request.headers.get("X-Line-Signature", "")
    body = await request.body()

    try:
        handler.handle(body.decode("utf-8"), signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    return {"status": "ok"}


@handler.add(MessageEvent, message=TextMessage)
def handle_text(event: MessageEvent):
    user_id = event.source.user_id
    text = event.message.text

    logger.info(f"[{user_id}] text: {text}")

    # ── GPT Q&A ────────────────────────────────────────────────────────────
    if gpt:
        # Check for custom system prompt override
        custom_prompt = get_user_state(user_id, "system_prompt")
        reply_text = gpt.reply(user_id, text, system_override=custom_prompt)
    else:
        reply_text = "GPT not configured. Set OPENAI_API_KEY."

    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )


@handler.add(MessageEvent, message=ImageMessage)
def handle_image(event: MessageEvent):
    user_id = event.source.user_id
    logger.info(f"[{user_id}] image received")

    if not photo:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="Photo handler not configured. Set OPENAI_API_KEY.")
        )
        return

    try:
        # Get image from LINE CDN
        message_id = event.message.id
        image_content = line_bot_api.get_message_content(message_id)
        image_bytes = image_content.content

        reply_text = photo.process_image(image_bytes)
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=reply_text)
        )
    except Exception as e:
        logger.error(f"Image processing error: {e}")
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=f"画像処理エラー: {str(e)}")
        )


@app.get("/")
def health():
    return {
        "status": "TMPL-1 LINE Bot running",
        "gpt": gpt is not None,
        "photo": photo is not None,
        "firestore": has_firestore,
    }


@app.post("/richmenu/setup")
def setup_rich_menu():
    """Create and activate default rich menu. POST once to configure."""
    try:
        manager = RichMenuManager()
        menu_id = manager.create_default_menu()
        manager.set_default_menu(menu_id)
        return {"status": "ok", "rich_menu_id": menu_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
