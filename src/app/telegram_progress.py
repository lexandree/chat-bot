"""Best-effort Telegram progress notifications for long-running CLI jobs."""

from __future__ import annotations

import json
import time
from typing import Any
from urllib import error, parse, request


class TelegramProgressNotifier:
    def __init__(
        self,
        *,
        enabled: bool,
        bot_token: str,
        chat_id: int,
        update_interval_seconds: int = 15,
    ) -> None:
        self.enabled = enabled and bool(bot_token) and bool(chat_id)
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.update_interval_seconds = update_interval_seconds
        self.message_id: int | None = None
        self._last_update_at = 0.0

    def _api_url(self, method: str) -> str:
        return f"https://api.telegram.org/bot{self.bot_token}/{method}"

    def _post(self, method: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        if not self.enabled:
            return None
        data = parse.urlencode(payload).encode("utf-8")
        req = request.Request(
            self._api_url(method),
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception:
            return None

    def start(self, text: str) -> None:
        if not self.enabled:
            return
        response = self._post(
            "sendMessage",
            {"chat_id": self.chat_id, "text": text, "disable_notification": "true"},
        )
        result = response.get("result", {}) if isinstance(response, dict) else {}
        message_id = result.get("message_id")
        if isinstance(message_id, int):
            self.message_id = message_id
        self._last_update_at = time.time()

    def update(self, text: str, *, force: bool = False) -> None:
        if not self.enabled or self.message_id is None:
            return
        now = time.time()
        if not force and (now - self._last_update_at) < self.update_interval_seconds:
            return
        self._post(
            "editMessageText",
            {
                "chat_id": self.chat_id,
                "message_id": self.message_id,
                "text": text,
                "disable_web_page_preview": "true",
            },
        )
        self._last_update_at = now

    def finish(self, text: str) -> None:
        if not self.enabled:
            return
        if self.message_id is None:
            self.start(text)
            return
        self.update(text, force=True)

