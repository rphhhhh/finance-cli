# finance-cli — трекер личных финансов

Консольная утилита для учёта доходов и расходов: фильтрация по категориям, датам и суммам, баланс и статистика по категориям и месяцам.

- Автор: Нордукян Рафаэль Арамаисович
- Группа: ИТ-5
- Репозиторий: https://github.com/rphhhhh/finance-cli

## Установка
Нужен Python 3.10 или новее.

```bash
git clone https://github.com/rphhhhh/finance-cli.git
cd finance-cli
pip install -r requirements.txt
pip install -e .
```

## Примеры запуска
Выполняются из корня репозитория. На Linux и macOS вместо `python` может понадобиться `python3`.

```bash
python main.py -i data/input.json -o data/output.json -m process --category продукты
python main.py -i data/input.json -o data/output.json -m analyze --min-amount 2000
python main.py -i data/input.json -o data/output.json -m stats --start 2026-11-01 --end 2026-11-30
python main.py -i data/input.csv -o data/output.json -m stats -v
```

## Формат входного файла
JSON: список операций. `amount` — число больше нуля, `date` — ГГГГ-ММ-ДД, `type` — `income` или `expense`.

```json
[
  {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"},
  {"amount": 15000.0, "category": "аренда", "date": "2026-11-06", "type": "expense"},
  {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense"},
  ...
]
```

CSV: те же поля в строке заголовка `amount,category,date,type`.

## Аргументы CLI
| Аргумент | Короткий | Обязателен | Назначение |
|---|---|---|---|
| `--input` | `-i` | да | входной файл .json или .csv |
| `--output` | `-o` | да | файл результата (JSON) |
| `--mode` | `-m` | да | `process`, `analyze`, `stats` |
| `--verbose` | `-v` | нет | уровень DEBUG |
| `--category` | — | нет | фильтр по категории |
| `--min-amount` | — | нет | минимальная сумма |
| `--start`, `--end` | — | нет | диапазон дат ГГГГ-ММ-ДД |
| `--type` | — | нет | `income` или `expense` |
| `--help` | `-h` | нет | справка |

Коды выхода: 0 — успех, 1 — ошибка файла, 2 — ошибка аргументов, 3 — ошибка данных.

## Структура
```
finance-cli/
├── main.py              CLI
├── profiling.py         замеры времени
├── README.md, REPORT.md, LICENSE
├── requirements.txt, pyproject.toml, .gitignore, .coveragerc
├── .github/workflows/tests.yml
├── data/input.json, input.csv
├── examples/demo_usage.sh
├── src/financecli/
│   ├── __init__.py, logger.py
│   ├── factories/transformers.py
│   ├── decorators/tools.py
│   ├── analyzers/analyzer.py
│   └── pipeline/processor.py
└── tests/ (conftest, test_factories, test_analyzers, test_pipeline)
```

## Тесты и профилирование
```bash
coverage run -m pytest
coverage report
python profiling.py
```
