# Вариант 1. «Последняя коробка»

Сервис резервирует товары в магазине настольных игр, отменяет резервы и показывает остатки.

## Установка

Нужен Python 3.12.

Windows (PowerShell):

```
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
```

macOS / Linux:

```
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Запуск

```
python -m uvicorn app:app
```

Документация: http://127.0.0.1:8000/docs

По умолчанию начальные данные берутся из `examples/config.json`.
Другой файл можно указать через переменную `APP_CONFIG`.

## Проверка

```
python -m pytest -q
ruff check .
```

## Демонстрационный сценарий

Команды выполняются по порядку на только что запущенном сервере, во втором терминале
(bash, в Windows подойдёт Git Bash).

1. Начальное состояние

```
curl -i http://127.0.0.1:8000/state
```

`200` `{"available":{"A":5},"active_ids":[]}`

2. Резерв всех пяти коробок

```
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r1","sku":"A","quantity":5}'
```

`201` `{"id":"r1"}`

3. Товара не осталось

```
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```

`409` `{"detail":"insufficient_stock"}`

4. Отмена первого резерва

```
curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
```

`204`, тело пустое

5. Повторяем резерв r2

```
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```

`201` `{"id":"r2"}`

6. Итоговое состояние

```
curl -i http://127.0.0.1:8000/state
```

`200` `{"available":{"A":4},"active_ids":["r2"]}`

## GitHub Actions

- Запуск с ошибкой: https://github.com/isaevavilena4-lab/python_lab1/actions/runs/51676329486/job/159740671611?pr=1
- Запуск после исправления: https://github.com/isaevavilena4-lab/python_lab1/actions/runs/51677074644/job/159743141587?pr=1
