"""Точка входа консольной утилиты finance-cli."""

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from financecli import (FinanceTracker, TransactionPipeline,  # noqa: E402
                        create_amount_filter, create_category_filter,
                        create_date_range_filter, create_type_filter,
                        setup_logging)
from financecli.analyzers import parse_date  # noqa: E402
from financecli.pipeline import build_result, save_json  # noqa: E402

EXIT_OK, EXIT_IO, EXIT_ARGS, EXIT_DATA = 0, 1, 2, 3
logger = logging.getLogger("financecli.cli")


def iso_date(text: str) -> str:
    """Проверить аргумент-дату."""
    try:
        return parse_date(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"неверная дата '{text}', нужен формат ГГГГ-ММ-ДД") from None


def non_negative(text: str) -> float:
    """Проверить аргумент-сумму."""
    try:
        value = float(text)
    except ValueError:
        value = -1.0
    if not 0 <= value < float("inf"):
        raise argparse.ArgumentTypeError(f"нужно число >= 0, а не '{text}'")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Описать аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Трекер личных финансов")
    add = parser.add_argument
    add("-i", "--input", required=True, type=Path,
        help="входной файл .json или .csv")
    add("-o", "--output", required=True, type=Path,
        help="файл результата (JSON)")
    add("-m", "--mode", required=True,
        choices=["process", "analyze", "stats"], help="режим работы")
    add("-v", "--verbose", action="store_true", help="подробный лог (DEBUG)")
    add("--category", help="только указанная категория")
    add("--min-amount", type=non_negative, help="минимальная сумма")
    add("--start", type=iso_date, help="начальная дата ГГГГ-ММ-ДД")
    add("--end", type=iso_date, help="конечная дата ГГГГ-ММ-ДД")
    add("--type", choices=["income", "expense"], help="тип операций")
    return parser


def build_filters(args) -> list:
    """Создать фильтры по переданным аргументам."""
    filters = []
    if args.category is not None:
        filters.append(create_category_filter(args.category))
    if args.min_amount is not None:
        filters.append(create_amount_filter(args.min_amount))
    if args.start or args.end:
        filters.append(create_date_range_filter(args.start, args.end))
    if args.type:
        filters.append(create_type_filter(args.type))
    return filters


def main(argv=None) -> int:
    """Запустить утилиту и вернуть код выхода."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.start and args.end and args.start > args.end:
        parser.error("--start не может быть позже --end")
    if args.input.resolve() == args.output.resolve():
        parser.error("--output не должен совпадать с --input")

    setup_logging(ROOT / "data" / "app.log", args.verbose)
    logger.info("Запуск: режим %s, файл %s", args.mode, args.input)
    try:
        tracker = FinanceTracker.load(args.input)
        logger.info("Загружено операций: %d", len(tracker))
        tracker(TransactionPipeline(build_filters(args)).process)
        if not tracker:
            logger.warning("Нет операций, подходящих под условия")
        result = build_result(tracker, args.mode)
        save_json(result, args.output)
    except FileNotFoundError:
        logger.error("Файл не найден: %s", args.input)
        return EXIT_IO
    except OSError as error:
        logger.error("Ошибка работы с файлом: %s", error)
        return EXIT_IO
    except ValueError as error:
        logger.error("Ошибка данных: %s", error)
        return EXIT_DATA
    print(json.dumps(result, ensure_ascii=False, indent=2))
    logger.info("Результат сохранён: %s", args.output)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
