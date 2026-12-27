"""Общие фикстуры и путь к пакету."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]


@pytest.fixture
def records():
    """Небольшой набор операций."""
    return [
        {"amount": 1000, "category": "зарплата", "date": "2026-11-01",
         "type": "income"},
        {"amount": 300, "category": "Продукты", "date": "2026-11-10",
         "type": "expense"},
        {"amount": 100, "category": "транспорт", "date": "2026-12-01",
         "type": "expense"},
    ]
