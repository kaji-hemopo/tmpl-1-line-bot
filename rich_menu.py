"""
TMPL-1 LINE Bot — Rich Menu Setup
Creates LINE rich menu with configurable buttons.
Attach to webhook events or user actions.
"""
import os
from typing import Optional

try:
    from linebot import LineBotApi
    from linebot.models import RichMenu, RichMenuArea, RichMenuBounds, URIAction, PostbackAction
    HAS_LINE_SDK = True
except ImportError:
    HAS_LINE_SDK = False


DEFAULT_MENU = {
    "title": "メニュー",
    "areas": [
        {
            "label": "💬 質問する",
            "text": "質問",
            "action": "message",
        },
        {
            "label": "📷 写真を分析",
            "text": "写真",
            "action": "message",
        },
        {
            "label": "📋 使い方",
            "text": "使い方",
            "action": "message",
        },
        {
            "label": "🛒 注文する",
            "uri": "/liff",
            "action": "uri",
        },
    ],
}


class RichMenuManager:
    """Manages LINE rich menus for the bot."""

    def __init__(self, channel_access_token: Optional[str] = None):
        if not HAS_LINE_SDK:
            raise ImportError("line-bot-sdk required: pip install line-bot-sdk")
        self.line_api = LineBotApi(
            channel_access_token or os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
        )

    def create_default_menu(self) -> str:
        """Create and register the default rich menu. Returns rich_menu_id."""
        # Build rich menu model
        rich_menu = RichMenu(
            size=RichMenuBounds(width=2500, height=1686),
            selected=False,
            name="Default Menu",
            chat_bar_text="メニューを見る",
        )

        # Convert areas from our dict format to LINE RichMenuArea objects
        areas = []
        for i, area_def in enumerate(DEFAULT_MENU["areas"]):
            col = i % 4
            row = i // 4
            width = 833  # 2500/3 or 2500/4 depending on count
            height = 1686

            if len(DEFAULT_MENU["areas"]) <= 3:
                width = 2500 // len(DEFAULT_MENU["areas"])
            else:
                width = 833

            x = col * width
            y = 0

            bounds = RichMenuBounds(x=x, y=y, width=width, height=height)

            if area_def["action"] == "message":
                action = PostbackAction(
                    label=area_def["label"],
                    data=area_def.get("data", area_def["text"]),
                    display_text=area_def["text"],
                )
            else:
                action = URIAction(
                    label=area_def["label"],
                    uri=area_def.get("uri", "https://example.com"),
                )

            areas.append(RichMenuArea(bounds=bounds, action=action))

        rich_menu.areas = areas

        rich_menu_id = self.line_api.create_rich_menu(rich_menu)
        return rich_menu_id

    def set_menu_image(self, rich_menu_id: str, image_path: str):
        """Upload a PNG image for the rich menu (2500x1686px)."""
        with open(image_path, "rb") as f:
            self.line_api.create_rich_menu_image(rich_menu_id, f)

    def set_default_menu(self, rich_menu_id: str):
        """Set a rich menu as the default for all users."""
        self.line_api.set_default_rich_menu(rich_menu_id)

    def delete_menu(self, rich_menu_id: str):
        """Delete a rich menu."""
        self.line_api.delete_rich_menu(rich_menu_id)

    def link_to_user(self, rich_menu_id: str, user_id: str):
        """Link a rich menu to a specific user."""
        self.line_api.link_rich_menu_to_user(user_id, rich_menu_id)
