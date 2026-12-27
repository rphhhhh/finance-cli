# Итоговый проект: finance-cli

## 1. Титульная часть
| Поле | Значение |
|---|---|
| Название проекта | finance-cli — трекер личных финансов |
| Предметная область | Трекер личных финансов |
| Автор | Нордукян Рафаэль Арамаисович |
| Группа | ИТ-5 |
| Репозиторий | https://github.com/rphhhhh/finance-cli |
| Дата сдачи | 28.12.2026 |
| Версия | 1.0.0 |

## 2. Описание предметной области
### 2.1. Что делает проект
Утилита для тех, кто ведёт личный бюджет, например для студента. Загружает операции из файла, отбирает их по категории, сумме, дате и типу, считает доходы, расходы, баланс и доли категорий.

### 2.2. Какие данные обрабатываются
| Поле | Тип | Описание |
| --- | --- | --- |
| amount | float | сумма больше нуля |
| category | str | категория |
| date | str | дата ГГГГ-ММ-ДД |
| type | str | income или expense |

Формат входного файла: `.json` или `.csv`. JSON подходит для записей с разнотипными полями, CSV — для выгрузок из таблиц.

### 2.3. Пример входных данных
```json
[
  {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"},
  {"amount": 15000.0, "category": "аренда", "date": "2026-11-06", "type": "expense"},
  {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense"},
  ...
]
```

## 3. Архитектура проекта
### 3.1. Структура каталогов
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

### 3.2. Описание модулей
| Модуль | Назначение | ЛР |
| --- | --- | --- |
| factories/ | фильтры-замыкания | 8 |
| decorators/ | декораторы | 8 |
| analyzers/ | класс FinanceTracker | 7, 9 |
| pipeline/ | конвейер и сохранение | 8 |
| logger.py | настройка логирования | 11 |
| main.py | CLI | 10 |
| tests/ | юнит-тесты | 12 |

### 3.3. Реализованные компоненты
Фабрики-замыкания:
- `create_category_filter(category)` — по категории;
- `create_amount_filter(min_amount)` — по минимальной сумме;
- `create_date_range_filter(start, end)` — по датам;
- `create_type_filter(kind)` — по типу операции;
- `create_pipeline(filters)` — объединяет фильтры.

Декораторы: `@log_calls`, `@count_calls`, `@retry` (из ЛР 8); новые `@measure_time` (время выполнения) и `@cache_result` (кэш).

Класс-методы: `FinanceTracker.from_json`, `from_csv`, `load`.

Магические методы: `__len__`, `__str__`, `__call__`, `__iter__`.

### 3.4. Аргументы CLI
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

## 4. Результаты тестирования
### 4.1. Сводка тестов
| Показатель | Значение |
| --- | --- |
| Всего тестов | 40 |
| Пройдено | 40 |
| Провалено | 0 |
| Покрытие кода | 98% |

### 4.2. Вывод запуска тестов
```
tests/test_analyzers.py::test_totals_and_balance PASSED                 
tests/test_analyzers.py::test_empty_tracker_no_division_by_zero PASSED  
tests/test_analyzers.py::test_magic_methods_and_history PASSED          
tests/test_analyzers.py::test_from_json PASSED                          
tests/test_analyzers.py::test_from_csv PASSED                           
tests/test_analyzers.py::test_invalid_record[amount--1] PASSED          
tests/test_analyzers.py::test_invalid_record[amount-abc] PASSED         
tests/test_analyzers.py::test_invalid_record[amount-True] PASSED        
tests/test_analyzers.py::test_invalid_record[category- ] PASSED         
tests/test_analyzers.py::test_invalid_record[date-2026-13-01] PASSED    
tests/test_analyzers.py::test_invalid_record[type-gift] PASSED          
tests/test_analyzers.py::test_invalid_record[type-None] PASSED          
tests/test_analyzers.py::test_missing_field PASSED                      
tests/test_analyzers.py::test_bad_files[a.json-{oops] PASSED            
tests/test_analyzers.py::test_bad_files[a.json-{}] PASSED               
tests/test_analyzers.py::test_bad_files[a.csv-x,y\n] PASSED             
tests/test_analyzers.py::test_bad_files[a.txt-] PASSED                  
tests/test_factories.py::test_category_filter_ignores_case PASSED       
tests/test_factories.py::test_amount_filter_includes_boundary PASSED    
tests/test_factories.py::test_date_range_boundaries PASSED              
tests/test_factories.py::test_type_filter_and_pipeline PASSED           
tests/test_factories.py::test_empty_input PASSED                        
tests/test_factories.py::test_count_log_and_time_keep_metadata PASSED   
tests/test_factories.py::test_retry_succeeds_after_failures PASSED      
tests/test_factories.py::test_retry_raises_and_checks_times PASSED      
tests/test_factories.py::test_cache_result PASSED                       
tests/test_pipeline.py::test_pipeline_process_len_iter PASSED           
tests/test_pipeline.py::test_analyze_shares PASSED                      
tests/test_pipeline.py::test_unknown_mode PASSED                        
tests/test_pipeline.py::test_cli_modes[process] PASSED                  
tests/test_pipeline.py::test_cli_modes[analyze] PASSED                  
tests/test_pipeline.py::test_cli_modes[stats] PASSED                    
tests/test_pipeline.py::test_cli_all_filters PASSED                     
tests/test_pipeline.py::test_cli_missing_file PASSED                    
tests/test_pipeline.py::test_cli_bad_data PASSED                        
tests/test_pipeline.py::test_cli_output_is_directory PASSED             
tests/test_pipeline.py::test_cli_bad_arguments[extra0] PASSED           
tests/test_pipeline.py::test_cli_bad_arguments[extra1] PASSED           
tests/test_pipeline.py::test_cli_bad_arguments[extra2] PASSED           
tests/test_pipeline.py::test_cli_bad_arguments[extra3] PASSED           
============================== 40 passed in 0.15s ==============================
```

### 4.3. Отчёт о покрытии кода
```
Name                                       Stmts   Miss  Cover
--------------------------------------------------------------
main.py                                       80      3    96%
src/financecli/__init__.py                     6      0   100%
src/financecli/analyzers/__init__.py           2      0   100%
src/financecli/analyzers/analyzer.py          96      0   100%
src/financecli/decorators/__init__.py          2      0   100%
src/financecli/decorators/tools.py            53      0   100%
src/financecli/factories/__init__.py           2      0   100%
src/financecli/factories/transformers.py      29      0   100%
src/financecli/logger.py                      21      4    81%
src/financecli/pipeline/__init__.py            2      0   100%
src/financecli/pipeline/processor.py          37      0   100%
--------------------------------------------------------------
TOTAL                                        330      7    98%
```

### 4.4. Что покрывают тесты
| Модуль | Тестов | Что проверяется |
| --- | --- | --- |
| Фабрики | 5 | фильтры, границы, пустой ввод |
| Декораторы | 4 | метаданные, повторы, кэш |
| Класс-анализатор и файлы | 17 | магические методы, загрузка, неверные данные |
| Конвейер и CLI | 14 | режимы, коды выхода, отсутствующий файл |

## 5. Результаты профилирования
### 5.1. Профилирование через cProfile
Команда: `python profiling.py` (режим process, 50 000 записей, сортировка по собственному времени).

| Функция | Вызовов | Собственное время, с | Общее время, с |
| --- | --- | --- | --- |
| encoder.py:334(_iterencode_dict) | 2000017/1000017 | 0.520 | 0.940 |
| encoder.py:278(_iterencode_list) | 1000003 | 0.234 | 0.756 |
| encoder.py:414(_iterencode) | 1000017 | 0.163 | 1.102 |
| encoder.py:183(encode) | 1 | 0.107 | 1.228 |
| analyzer.py:25(validate) | 50000 | 0.105 | 0.191 |

### 5.2. Профилирование через timeit
| Функция | 1000 вызовов, с | Один вызов, мс |
| --- | --- | --- |
| category_filter(еда) | 0.0854 | 0.0854 |
| amount_filter(>=5000) | 0.0237 | 0.0237 |

### 5.3. Сравнение режимов работы
| Режим | Время, с |
| --- | --- |
| process | 0.360 |
| analyze | 0.100 |
| stats | 0.224 |

### 5.4. Узкое место и рекомендация
Узкое место: запись результата в режиме process — JSON-кодировщик с отступами обходит все операции.

Рекомендация: добавить запись без отступов или сохранять большие выборки в CSV.

Выполненная оптимизация: `@cache_result` для разбора дат. Без кэша 0.1627 с, с кэшем 0.0079 с (в 21 раз быстрее).

## 6. Выводы
### 6.1. Что удалось
- Три режима работы, загрузка JSON и CSV, фабрики и конвейер.
- Логирование и 40 тестов с покрытием 98%.

### 6.2. Что не удалось / трудности
- Суммы хранятся в float и округляются до копеек.
- Весь файл загружается в память; добавлять операции из командной строки нельзя.

### 6.3. Что можно улучшить
- Перейти на Decimal, добавить команду добавления операции и ротацию логов.

---

## Приложение А. Примеры запуска
```bash
python main.py -i data/input.json -o data/output.json -m process --category продукты
python main.py -i data/input.json -o data/output.json -m analyze --min-amount 2000
python main.py -i data/input.json -o data/output.json -m stats --start 2026-11-01 --end 2026-11-30
python main.py -i data/input.csv -o data/output.json -m stats -v
```

## Приложение Б. Пример data/app.log
```
2026-12-27 09:11:57,427 [INFO] financecli.cli: Результат сохранён: data/output.json
2026-12-27 09:11:57,462 [INFO] financecli.cli: Запуск: режим stats, файл data/input.csv
2026-12-27 09:11:57,462 [DEBUG] financecli.decorators.tools: Вызов load, args=(<class 'finan...nanceTracker'>, PosixPath('data/input.csv')), kwargs={}
2026-12-27 09:11:57,464 [DEBUG] financecli.decorators.tools: Результат load: <financecli.a...x7f19625f4770>
2026-12-27 09:11:57,464 [INFO] financecli.cli: Загружено операций: 2
2026-12-27 09:11:57,464 [DEBUG] financecli.decorators.tools: process выполнена за 0.002 мс
2026-12-27 09:11:57,464 [DEBUG] financecli.decorators.tools: Вызов save_json, args=({'average_expense': 3500.0, 'balance': 46500.0, 'by_month': {'2026-11': {'expense': 3500.0, 'income': 50000.0}}, 'count': 2, ...}, PosixPath('data/output.json')), kwargs={}
2026-12-27 09:11:57,465 [DEBUG] financecli.decorators.tools: Результат save_json: None
2026-12-27 09:11:57,465 [INFO] financecli.cli: Результат сохранён: data/output.json
```

## Приложение В. История коммитов
```
* 7d991d0 (HEAD -> main) docs: add readme and report
*   d7b4584 merge: feature/quality
|\
| * 2e51f68 (feature/quality) perf: add profiling and CI workflow
| * 77cab54 test: add unit tests
|/
*   3071418 merge: feature/core
|\
| * e7b0baa (feature/core) feat: add command line interface
| * 28be0d0 feat: add finance tracker core
|/
* 5112683 chore: init project
```
