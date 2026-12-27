"""Тесты конвейера и CLI."""

import json
import logging

import pytest

import main as cli
from financecli import FinanceTracker, TransactionPipeline, create_type_filter
from financecli.pipeline import build_result


@pytest.fixture(autouse=True)
def temp_log(tmp_path, monkeypatch):
    """Писать лог тестов во временный каталог."""
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    yield
    logger = logging.getLogger("financecli")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


@pytest.fixture
def source(tmp_path, records):
    """Временный входной файл."""
    path = tmp_path / "in.json"
    path.write_text(json.dumps(records), encoding="utf-8")
    return path


def test_pipeline_process_len_iter(records):
    """Класс-конвейер."""
    pipe = TransactionPipeline([create_type_filter("income")])
    assert len(pipe.process(records)) == 1
    assert len(pipe) == len(list(pipe)) == 1


def test_analyze_shares(records):
    """Доли категорий в процентах."""
    result = build_result(FinanceTracker(records), "analyze")
    assert result["categories"]["Продукты"]["share_percent"] == 75.0


def test_unknown_mode(records):
    """Неизвестный режим."""
    with pytest.raises(ValueError):
        build_result(FinanceTracker(records), "zzz")


@pytest.mark.parametrize("mode", ["process", "analyze", "stats"])
def test_cli_modes(source, tmp_path, mode):
    """Все режимы создают файл и пишут лог."""
    out = tmp_path / "out.json"
    code = cli.main(["-i", str(source), "-o", str(out), "-m", mode, "-v"])
    assert code == 0
    assert json.loads(out.read_text(encoding="utf-8"))
    assert (tmp_path / "data" / "app.log").exists()


def test_cli_all_filters(source, tmp_path):
    """Фильтры из аргументов влияют на результат."""
    out = tmp_path / "out.json"
    cli.main(["-i", str(source), "-o", str(out), "-m", "stats",
              "--category", "продукты", "--min-amount", "100",
              "--start", "2026-11-01", "--end", "2026-11-30",
              "--type", "expense"])
    assert json.loads(out.read_text(encoding="utf-8"))["expense"] == 300


def test_cli_missing_file(tmp_path):
    """Несуществующий файл: код 1."""
    args = ["-i", str(tmp_path / "no.json"), "-o", str(tmp_path / "o.json")]
    assert cli.main(args + ["-m", "stats"]) == 1


def test_cli_bad_data(tmp_path):
    """Плохие данные: код 3."""
    path = tmp_path / "bad.json"
    path.write_text("[1]", encoding="utf-8")
    args = ["-i", str(path), "-o", str(tmp_path / "o.json"), "-m", "stats"]
    assert cli.main(args) == 3


def test_cli_output_is_directory(source, tmp_path):
    """Ошибка записи: код 1."""
    args = ["-i", str(source), "-o", str(tmp_path), "-m", "stats"]
    assert cli.main(args) == 1


@pytest.mark.parametrize("extra", [
    ["--start", "плохо"], ["--min-amount", "-5"], ["--min-amount", "x"],
    ["--start", "2026-12-01", "--end", "2026-01-01"],
])
def test_cli_bad_arguments(source, tmp_path, extra):
    """Ошибки аргументов: код 2."""
    args = ["-i", str(source), "-o", str(tmp_path / "o.json"), "-m", "stats"]
    with pytest.raises(SystemExit) as error:
        cli.main(args + extra)
    assert error.value.code == 2
