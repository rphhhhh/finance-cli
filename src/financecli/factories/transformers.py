"""Фабрики фильтров: каждая возвращает функцию-замыкание."""


def create_category_filter(category: str):
    """Создать фильтр по категории (без учёта регистра)."""
    wanted = category.strip().casefold()

    def category_filter(items):
        return [t for t in items if t["category"].casefold() == wanted]
    category_filter.__name__ = f"category_filter({category})"
    return category_filter


def create_amount_filter(min_amount: float):
    """Создать фильтр: сумма не меньше min_amount."""
    def amount_filter(items):
        return [t for t in items if t["amount"] >= min_amount]
    amount_filter.__name__ = f"amount_filter(>={min_amount})"
    return amount_filter


def create_date_range_filter(start: str | None = None,
                             end: str | None = None):
    """Создать фильтр по датам ГГГГ-ММ-ДД, границы включены."""
    def date_range_filter(items):
        return [t for t in items
                if (start is None or t["date"] >= start)
                and (end is None or t["date"] <= end)]
    date_range_filter.__name__ = f"date_range_filter({start}..{end})"
    return date_range_filter


def create_type_filter(kind: str):
    """Создать фильтр по типу операции: income или expense."""
    def type_filter(items):
        return [t for t in items if t["type"] == kind]
    type_filter.__name__ = f"type_filter({kind})"
    return type_filter


def create_pipeline(filters):
    """Объединить несколько фильтров в одну функцию."""
    steps = list(filters)

    def pipeline(items):
        for step in steps:
            items = step(items)
        return items
    pipeline.__name__ = "pipeline"
    return pipeline
