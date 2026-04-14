"""
TMPL-1 LINE Bot — GPT Q&A Handler
Swap in OPENAI_API_KEY → prompt → reply.
Handles: text messages, conversation context, system prompt config.
"""
import os
import json
from typing import Optional

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


class GPTHandler:
    """GPT-powered reply module for LINE bots."""

    SYSTEM_PROMPT = (
        "あなたは有帮助なアシスタントです。"
        "ユーザーの質問，简潔で実用的に回答してください。"
        "必要に応じて日本語で答えてください。"
    )

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        if not HAS_OPENAI:
            raise ImportError("openai package required: pip install openai")
        self.client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"))
        self.model = model
        self.conversations: dict[str, list[dict]] = {}

    def reply(self, user_id: str, user_message: str, system_override: Optional[str] = None) -> str:
        """
        Generate GPT reply for a user's LINE message.
        Maintains per-user conversation history (in-memory, reset on restart).
        """
        if user_id not in self.conversations:
            self.conversations[user_id] = []

        system = system_override or self.SYSTEM_PROMPT

        messages = [{"role": "system", "content": system}]
        messages.extend(self.conversations[user_id])
        messages.append({"role": "user", "content": user_message})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=500,
            temperature=0.7,
        )

        reply = response.choices[0].message.content.strip()

        # Store history (keep last 10 turns to avoid token bloat)
        self.conversations[user_id].append({"role": "user", "content": user_message})
        self.conversations[user_id].append({"role": "assistant", "content": reply})
        if len(self.conversations[user_id]) > 20:
            self.conversations[user_id] = self.conversations[user_id][-20:]

        return reply

    def clear_history(self, user_id: str):
        """Reset conversation history for a user."""
        self.conversations.pop(user_id, None)

    def set_system_prompt(self, user_id: str, system_prompt: str):
        """Set a custom system prompt for a specific user (persist in conversation)."""
        if user_id not in self.conversations:
            self.conversations[user_id] = []
        self.conversations[user_id] = [
            {"role": "system", "content": system_prompt}
        ]
