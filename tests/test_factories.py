"""Тесты фабрик и декораторов."""

import pytest

from financecli.decorators import (cache_result, count_calls, log_calls,
                                   measure_time, retry)
from financecli.factories import (create_amount_filter,
                                  create_category_filter,
                                  create_date_range_filter, create_pipeline,
                                  create_type_filter)


def test_category_filter_ignores_case(records):
    """Регистр категории не важен."""
    assert len(create_category_filter("продукты")(records)) == 1


def test_amount_filter_includes_boundary(records):
    """Граничная сумма входит в результат."""
    assert len(create_amount_filter(300)(records)) == 2


def test_date_range_boundaries(records):
    """Границы диапазона включены."""
    result = create_date_range_filter("2026-11-10", "2026-12-01")(records)
    assert len(result) == 2


def test_type_filter_and_pipeline(records):
    """Конвейерная фабрика применяет фильтры по очереди."""
    pipe = create_pipeline([create_type_filter("expense"),
                            create_amount_filter(200)])
    assert [t["amount"] for t in pipe(records)] == [300]


def test_empty_input():
    """Пустой список остаётся пустым."""
    assert create_amount_filter(1)([]) == []


def test_count_log_and_time_keep_metadata():
    """Декораторы сохраняют имя и результат."""
    @count_calls
    @log_calls
    @measure_time
    def double(x):
        """Удвоить."""
        return x * 2

    assert double(2) == 4
    assert double.call_count == 1
    assert (double.__name__, double.__doc__) == ("double", "Удвоить.")


def test_retry_succeeds_after_failures():
    """Третья попытка проходит."""
    calls = []

    @retry(times=3)
    def unstable():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError("сбой")
        return "ok"

    assert unstable() == "ok"


def test_retry_raises_and_checks_times():
    """После всех попыток исключение пробрасывается."""
    @retry(times=2)
    def broken():
        return 1 / 0

    with pytest.raises(ZeroDivisionError):
        broken()
    with pytest.raises(ValueError):
        retry(times=0)


def test_cache_result():
    """Повторный вызов берётся из кэша."""
    calls = []

    @cache_result
    def square(x):
        calls.append(x)
        return x * x

    assert (square(3), square(3), len(calls)) == (9, 9, 1)
