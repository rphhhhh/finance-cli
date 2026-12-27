"""Тесты FinanceTracker."""

import json

import pytest

from financecli import DataError, FinanceTracker, create_type_filter


def test_totals_and_balance(records):
    """Итоги и баланс."""
    tracker = FinanceTracker(records)
    assert tracker.total("income") == 1000
    assert tracker.balance() == 600
    assert tracker.average_expense() == 200


def test_empty_tracker_no_division_by_zero():
    """Средняя трата пустого набора равна нулю."""
    tracker = FinanceTracker([])
    assert (len(tracker), tracker.average_expense()) == (0, 0.0)


def test_magic_methods_and_history(records):
    """__call__, __len__, __iter__, __str__."""
    tracker = FinanceTracker(records)(create_type_filter("expense"))
    assert len(tracker) == len(list(tracker)) == 2
    assert "операций 2" in str(tracker)
    assert tracker.history() == ["type_filter(expense)"]


def test_from_json(tmp_path, records):
    """Загрузка JSON."""
    path = tmp_path / "a.json"
    path.write_text(json.dumps(records), encoding="utf-8")
    assert len(FinanceTracker.from_json(path)) == 3


def test_from_csv(tmp_path):
    """Загрузка CSV с BOM."""
    path = tmp_path / "a.csv"
    path.write_text("amount,category,date,type\n5,еда,2026-01-01,expense\n",
                    encoding="utf-8-sig")
    assert FinanceTracker.load(path).total("expense") == 5


@pytest.mark.parametrize("field,value", [
    ("amount", -1), ("amount", "abc"), ("amount", True), ("category", " "),
    ("date", "2026-13-01"), ("type", "gift"), ("type", None),
])
def test_invalid_record(records, field, value):
    """Неверные значения отклоняются."""
    records[0][field] = value
    with pytest.raises(DataError):
        FinanceTracker(records)


def test_missing_field():
    """Отсутствующее поле."""
    with pytest.raises(DataError):
        FinanceTracker([{"amount": 1}])


@pytest.mark.parametrize("name,text", [
    ("a.json", "{oops"), ("a.json", "{}"), ("a.csv", "x,y\n"),
    ("a.txt", ""),
])
def test_bad_files(tmp_path, name, text):
    """Повреждённые и неподдерживаемые файлы."""
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    with pytest.raises(DataError):
        FinanceTracker.load(path)
