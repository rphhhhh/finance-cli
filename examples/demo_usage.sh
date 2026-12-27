#!/usr/bin/env bash
# Примеры запуска; выполнять из корня репозитория.
set -e
python main.py -i data/input.json -o data/output.json -m process --category продукты
python main.py -i data/input.json -o data/output.json -m analyze --min-amount 2000
python main.py -i data/input.json -o data/output.json -m stats --start 2026-11-01 --end 2026-11-30
python main.py -i data/input.csv -o data/output.json -m stats -v
