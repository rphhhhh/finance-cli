"""Профилирование: cProfile, timeit и сравнение режимов."""

import cProfile
import io
import json
import pstats
import random
import sys
import tempfile
import timeit
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from financecli import (FinanceTracker, create_amount_filter,  # noqa: E402
                        create_category_filter)
from financecli.analyzers import parse_date  # noqa: E402
from financecli.pipeline import build_result, save_json  # noqa: E402

SIZE = 50_000


def make_records(size: int) -> list:
    """Сгенерировать тестовые операции."""
    random.seed(1)
    return [{"amount": random.randint(100, 9000),
             "category": random.choice(["еда", "аренда", "такси"]),
             "date": f"2026-{random.randint(1, 12):02}-"
                     f"{random.randint(1, 28):02}",
             "type": random.choice(["income", "expense"])}
            for _ in range(size)]


def run(source: Path, target: Path, mode: str) -> None:
    """Полный цикл: загрузка, расчёт, сохранение."""
    parse_date.cache_clear()
    save_json(build_result(FinanceTracker.load(source), mode), target)


def main() -> None:
    """Выполнить все замеры и вывести отчёт."""
    records = make_records(SIZE)
    with tempfile.TemporaryDirectory() as folder:
        source, target = Path(folder, "in.json"), Path(folder, "out.json")
        source.write_text(json.dumps(records), encoding="utf-8")

        profiler = cProfile.Profile()
        profiler.runcall(run, source, target, "process")
        stream = io.StringIO()
        stats = pstats.Stats(profiler, stream=stream).strip_dirs()
        stats.sort_stats("tottime").print_stats(5)
        print(f"=== cProfile: process, {SIZE} записей ===")
        print(stream.getvalue().strip())

        print("\n=== timeit: 1000 вызовов, 1000 записей ===")
        sample = records[:1000]
        for func in (create_category_filter("еда"),
                     create_amount_filter(5000)):
            seconds = timeit.timeit(lambda: func(sample), number=1000)
            print(f"{func.__name__}: {seconds:.4f} с "
                  f"({seconds:.4f} мс на вызов)")

        print("\n=== Режимы (среднее из 3 запусков) ===")
        for mode in ("process", "analyze", "stats"):
            seconds = timeit.timeit(
                lambda: run(source, target, mode), number=3) / 3
            print(f"{mode}: {seconds:.3f} с")

    print("\n=== Оптимизация: разбор 50000 дат ===")
    dates = [r["date"] for r in records]
    before = timeit.timeit(
        lambda: [datetime.strptime(d, "%Y-%m-%d").date() for d in dates],
        number=1)
    parse_date.cache_clear()
    after = timeit.timeit(lambda: [parse_date(d) for d in dates], number=1)
    print(f"без кэша: {before:.4f} с; @cache_result: {after:.4f} с; "
          f"ускорение в {before / after:.0f} раз")


if __name__ == "__main__":
    main()
