"""Конвейер: фильтрация, подсчёт итогов и сохранение."""

import json
import logging
from pathlib import Path

from ..decorators import count_calls, log_calls, measure_time, retry

logger = logging.getLogger(__name__)


class TransactionPipeline:
    """Последовательно применяет фильтры к транзакциям."""

    def __init__(self, filters=()):
        """Сохранить копию списка фильтров."""
        self._filters = list(filters)

    @measure_time
    @count_calls
    def process(self, items) -> list:
        """Пропустить операции через все фильтры."""
        current = list(items)
        for step in self._filters:
            current = step(current)
            logger.debug("[%s] осталось: %d", step.__name__, len(current))
        return current

    def __len__(self) -> int:
        """Количество фильтров."""
        return len(self._filters)

    def __iter__(self):
        """Перебор фильтров."""
        return iter(self._filters)


def build_result(tracker, mode: str) -> dict:
    """Собрать результат для режима process, analyze или stats."""
    if mode == "process":
        rows = sorted(tracker, key=lambda t: t["date"])
        return {"count": len(rows), "balance": tracker.balance(),
                "transactions": rows}
    if mode == "analyze":
        total = tracker.total("expense")
        categories = {
            name: {"sum": value,
                   "share_percent": round(value / total * 100, 1)}
            for name, value in tracker.expenses_by_category().items()
        }
        return {"total_expense": total,
                "average_expense": tracker.average_expense(),
                "categories": categories}
    if mode == "stats":
        return {"count": len(tracker),
                "income": tracker.total("income"),
                "expense": tracker.total("expense"),
                "balance": tracker.balance(),
                "average_expense": tracker.average_expense(),
                "by_month": tracker.by_month()}
    raise ValueError(f"Неизвестный режим: {mode}")


@log_calls
@retry(times=3, exceptions=(BlockingIOError, InterruptedError))
def save_json(result: dict, path) -> None:
    """Записать результат в JSON-файл, создав каталоги."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                      encoding="utf-8")
