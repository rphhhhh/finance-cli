"""Декораторы: логирование, подсчёт, повторы, замер времени, кэш."""

import functools
import logging
import reprlib
import time

logger = logging.getLogger(__name__)


def log_calls(func):
    """Записать в лог имя функции, аргументы и результат."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов %s, args=%s, kwargs=%s", func.__name__,
                     reprlib.repr(args), reprlib.repr(kwargs))
        result = func(*args, **kwargs)
        logger.debug("Результат %s: %s", func.__name__,
                     reprlib.repr(result))
        return result
    return wrapper


def count_calls(func):
    """Считать количество вызовов в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times=3, exceptions=(Exception,)):
    """Повторять вызов функции при указанных исключениях."""
    if times < 1:
        raise ValueError("times должно быть не меньше 1")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    logger.warning("%s: попытка %d из %d не удалась: %s",
                                   func.__name__, attempt, times, error)
                    if attempt == times:
                        raise
        return wrapper
    return decorator


def measure_time(func):
    """Замерить и записать в лог время выполнения функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = (time.perf_counter() - start) * 1000
            logger.debug("%s выполнена за %.3f мс", func.__name__, elapsed)
    return wrapper


def cache_result(func):
    """Кэшировать результат функции с хешируемыми аргументами."""
    cache = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]
    wrapper.cache_clear = cache.clear
    return wrapper
