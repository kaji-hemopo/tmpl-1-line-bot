"""
TMPL-1 LINE Bot — Photo Handler
Receives LINE image → GPT-4o Vision → extracts text/reply.
Use for: business card OCR, receipt parsing, menu translation, inventory check.
"""
import base64
import os
from typing import Optional

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


VISION_PROMPT = (
    "この画像の内容を詳細に説明してください。"
    "テキストが写っている場合は、その内容を正確に表示してください。"
    "商品の場合は名前と価格を示してください。"
)


class PhotoHandler:
    """Handles LINE image messages with GPT-4o Vision."""

    def __init__(self, api_key: Optional[str] = None):
        if not HAS_OPENAI:
            raise ImportError("openai package required: pip install openai")
        self.client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"))

    def process_image(
        self,
        image_data: bytes,
        prompt: str = VISION_PROMPT,
        detail: str = "auto"
    ) -> str:
        """
        Send image bytes to GPT-4o Vision and return description.
        detail: 'low', 'high', or 'auto' (default)
        """
        b64 = base64.b64encode(image_data).decode("utf-8")

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{b64}",
                                "detail": detail,
                            },
                        },
                    ],
                }
            ],
            max_tokens=800,
        )

        return response.choices[0].message.content.strip()

    def process_image_url(self, image_url: str, prompt: str = VISION_PROMPT) -> str:
        """
        Process an image from a URL (e.g. LINE CDN image URL).
        Requires LINE Access Token to fetch images from LINE CDN.
        """
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()
