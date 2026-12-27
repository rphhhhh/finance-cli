"""Загрузка, проверка и анализ транзакций."""

import csv
import json
import math
from datetime import date, datetime
from pathlib import Path

from ..decorators import cache_result, log_calls

TYPES = ("income", "expense")
FIELDS = ("amount", "category", "date", "type")


class DataError(ValueError):
    """Ошибка формата входных данных."""


@cache_result
def parse_date(text: str) -> date:
    """Разобрать дату ГГГГ-ММ-ДД; повторные даты берутся из кэша."""
    return datetime.strptime(text, "%Y-%m-%d").date()


def validate(record, number: int) -> dict:
    """Проверить одну запись и вернуть её нормализованную копию."""
    try:
        amount = record["amount"]
        if isinstance(amount, bool):
            raise ValueError("сумма не является числом")
        amount = float(amount)
        if not math.isfinite(amount) or amount <= 0:
            raise ValueError("сумма должна быть больше нуля")
        category = record["category"].strip()
        if not category:
            raise ValueError("пустая категория")
        day = parse_date(record["date"].strip()).isoformat()
        kind = record["type"].strip().lower()
        if kind not in TYPES:
            raise ValueError("тип должен быть income или expense")
    except KeyError as error:
        raise DataError(f"Запись {number}: нет поля {error}") from error
    except (TypeError, ValueError, AttributeError) as error:
        raise DataError(f"Запись {number}: {error}") from error
    return {"amount": amount, "category": category,
            "date": day, "type": kind}


class FinanceTracker:
    """Набор транзакций с методами анализа."""

    def __init__(self, transactions=()):
        """Проверить и сохранить транзакции."""
        self._items = [validate(record, number) for number, record
                       in enumerate(transactions, start=1)]
        self._history = []

    @classmethod
    def from_json(cls, path) -> "FinanceTracker":
        """Создать трекер из JSON-файла со списком операций."""
        text = Path(path).read_text(encoding="utf-8-sig")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise DataError(f"Некорректный JSON: {error}") from error
        if not isinstance(data, list):
            raise DataError("JSON должен содержать список операций")
        return cls(data)

    @classmethod
    def from_csv(cls, path) -> "FinanceTracker":
        """Создать трекер из CSV-файла с заголовком."""
        with Path(path).open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            missing = set(FIELDS) - set(reader.fieldnames or ())
            if missing:
                names = ", ".join(sorted(missing))
                raise DataError(f"В CSV нет столбцов: {names}")
            return cls(list(reader))

    @classmethod
    @log_calls
    def load(cls, path) -> "FinanceTracker":
        """Выбрать конструктор по расширению файла."""
        loaders = {".json": cls.from_json, ".csv": cls.from_csv}
        loader = loaders.get(Path(path).suffix.lower())
        if loader is None:
            raise DataError("Поддерживаются только файлы .json и .csv")
        return loader(path)

    def __len__(self) -> int:
        """Количество операций."""
        return len(self._items)

    def __iter__(self):
        """Перебор копий операций."""
        return (dict(item) for item in self._items)

    def __call__(self, filter_func) -> "FinanceTracker":
        """Применить фильтр к трекеру и запомнить его имя."""
        self._items = filter_func(self._items)
        self._history.append(filter_func.__name__)
        return self

    def __str__(self) -> str:
        """Краткое описание трекера."""
        return (f"FinanceTracker: операций {len(self)}, "
                f"баланс {self.balance():.2f}")

    def history(self) -> list:
        """Имена применённых фильтров."""
        return list(self._history)

    def total(self, kind: str) -> float:
        """Сумма операций указанного типа."""
        return round(math.fsum(t["amount"] for t in self._items
                               if t["type"] == kind), 2)

    def balance(self) -> float:
        """Доходы минус расходы."""
        return round(self.total("income") - self.total("expense"), 2)

    def expenses_by_category(self) -> dict:
        """Расходы по категориям, от больших к меньшим."""
        totals = {}
        for item in self._items:
            if item["type"] == "expense":
                name = item["category"]
                totals[name] = totals.get(name, 0) + item["amount"]
        ordered = sorted(totals.items(), key=lambda pair: -pair[1])
        return {name: round(value, 2) for name, value in ordered}

    def average_expense(self) -> float:
        """Средняя трата; 0, если расходов нет."""
        count = sum(t["type"] == "expense" for t in self._items)
        return round(self.total("expense") / count, 2) if count else 0.0

    def by_month(self) -> dict:
        """Доходы и расходы по месяцам."""
        months = {}
        for item in sorted(self._items, key=lambda t: t["date"]):
            row = months.setdefault(item["date"][:7],
                                    {"income": 0.0, "expense": 0.0})
            row[item["type"]] = round(row[item["type"]] + item["amount"], 2)
        return months
