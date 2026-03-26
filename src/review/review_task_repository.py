"""Repository for operational review tasks."""

from __future__ import annotations


class ReviewTaskRepository:
    def __init__(self) -> None:
        self._tasks: dict[str, dict[str, object]] = {}

    def save(self, task: dict[str, object]) -> dict[str, object]:
        self._tasks[str(task["review_task_id"])] = task
        return task

