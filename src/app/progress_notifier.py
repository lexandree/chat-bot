"""Composable progress notifiers for CLI, notebooks, and Telegram."""

from __future__ import annotations

from typing import Protocol


class ProgressNotifier(Protocol):
    def start(self, text: str) -> None: ...

    def update(self, text: str, *, force: bool = False) -> None: ...

    def finish(self, text: str) -> None: ...


class CompositeProgressNotifier:
    def __init__(self, *notifiers: ProgressNotifier) -> None:
        self.notifiers = [notifier for notifier in notifiers if notifier is not None]

    def start(self, text: str) -> None:
        for notifier in self.notifiers:
            notifier.start(text)

    def update(self, text: str, *, force: bool = False) -> None:
        for notifier in self.notifiers:
            notifier.update(text, force=force)

    def finish(self, text: str) -> None:
        for notifier in self.notifiers:
            notifier.finish(text)
