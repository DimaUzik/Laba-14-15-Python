# Laba-14-15-Python: сервіс скорочення посилань

REST API на Flask із базою SQLite. Приймає довгу адресу, повертає короткий код, перенаправляє за ним і рахує переходи. Варіант 13, лабораторна робота 14-15 (Pet-проєкт).

## Можливості

- створення короткого посилання з випадковим або власним кодом
- необов'язковий термін дії посилання
- перенаправлення з підрахунком переходів
- перегляд статистики, список і видалення посилань
- валідація адрес (лише http/https) і кодів

## Запуск

```
pip install -r requirements.txt
python src/run.py
```

Приклад:

```
curl -X POST http://127.0.0.1:5000/api/shorten -H "Content-Type: application/json" -d '{"url": "https://example.com"}'
```

## Тести

```
python -m pytest --cov=src/shortener
```

## Структура

```
src/shortener/codes.py    генерація та перевірка кодів і URL
src/shortener/storage.py  робота з SQLite
src/shortener/app.py      Flask-застосунок (ендпоінти)
src/run.py                запуск сервера
tests/                    тести pytest
docs/API.md               опис API
REPORT.md                 звіт
```

Повний опис ендпоінтів: [docs/API.md](docs/API.md). Звіт: [REPORT.md](REPORT.md).
