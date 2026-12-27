"""Трекер личных финансов: учёт доходов и расходов."""

from .analyzers import DataError, FinanceTracker
from .factories import (create_amount_filter, create_category_filter,
                        create_date_range_filter, create_pipeline,
                        create_type_filter)
from .logger import setup_logging
from .pipeline import TransactionPipeline

__version__ = "1.0.0"

__all__ = [
    "DataError",
    "FinanceTracker",
    "TransactionPipeline",
    "create_amount_filter",
    "create_category_filter",
    "create_date_range_filter",
    "create_pipeline",
    "create_type_filter",
    "setup_logging",
]
