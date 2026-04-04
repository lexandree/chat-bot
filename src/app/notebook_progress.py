"""Notebook-native progress display for Colab and Jupyter."""

from __future__ import annotations

import html
import time

try:  # pragma: no cover - notebook-only dependency
    from IPython.display import HTML, display
except ImportError:  # pragma: no cover - non-notebook runtimes
    HTML = None
    display = None


class NotebookProgressNotifier:
    def __init__(
        self,
        *,
        enabled: bool = True,
        title: str = "Batch Job",
        update_interval_seconds: int = 5,
    ) -> None:
        self.enabled = enabled and HTML is not None and display is not None
        self.title = title
        self.update_interval_seconds = update_interval_seconds
        self._last_update_at = 0.0
        self._handle = None

    def _render(self, text: str, *, state: str) -> str:
        lines = [html.escape(line) for line in text.splitlines() if line.strip()]
        body = "".join(f"<div>{line}</div>" for line in lines)
        accent = {
            "running": "#2563eb",
            "finished": "#15803d",
            "failed": "#b91c1c",
            "starting": "#7c3aed",
        }.get(state, "#2563eb")
        return f"""
<div style="
    border:1px solid #dbe3ef;
    border-left:6px solid {accent};
    border-radius:14px;
    padding:16px 18px;
    margin:10px 0;
    background:linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
    box-shadow:0 6px 18px rgba(15, 23, 42, 0.06);
    font-family:ui-monospace, SFMono-Regular, Menlo, monospace;
    color:#0f172a;">
  <div style="font-family:ui-sans-serif, system-ui; font-size:14px; font-weight:700; margin-bottom:10px;">
    {html.escape(self.title)}
  </div>
  <div style="font-size:13px; line-height:1.55;">
    {body}
  </div>
</div>
"""

    def _show(self, text: str, *, state: str, force: bool = False) -> None:
        if not self.enabled:
            return
        now = time.time()
        if not force and (now - self._last_update_at) < self.update_interval_seconds:
            return
        payload = HTML(self._render(text, state=state))
        if self._handle is None:
            self._handle = display(payload, display_id=True)
        else:
            self._handle.update(payload)
        self._last_update_at = now

    def start(self, text: str) -> None:
        self._show(text, state="starting", force=True)

    def update(self, text: str, *, force: bool = False) -> None:
        self._show(text, state="running", force=force)

    def finish(self, text: str) -> None:
        state = "failed" if "error=" in text.lower() or " failed" in text.lower() else "finished"
        self._show(text, state=state, force=True)
