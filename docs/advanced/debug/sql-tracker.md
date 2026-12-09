---
title: "SqlTracker: отслеживание SQL-запросов"
description: "Класс Bitrix\\Main\\Diag\\SqlTracker: включение трекинга через startTracker, получение запросов getQueries и анализ времени выполнения."
ai_summary: "SqlTracker фиксирует SQL-запросы, их длительность и источник вызова. Трекинг включается методом startTracker() у соединения, останавливается stopTracker(), а запросы извлекаются через getTracker()->getQueries(). Каждый запрос — объект SqlTrackerQuery с getSql() и getTime()."
tags: [bitrix, debug, sql, sqltracker, database, performance]
---

# SqlTracker: отслеживание SQL-запросов

## Описание

Инструмент `SqlTracker` помогает отслеживать, какие SQL-запросы выполняются, сколько времени занимают и откуда вызываются. Трекер является объектом класса `Bitrix\Main\Diag\SqlTracker`.

Используйте его, когда нужно найти медленные запросы, лишние обращения в цикле (N+1) или убедиться, что ORM не выполняет неожиданных выборок. Трекер показывает не только текст SQL, но и время каждого запроса, поэтому по нему удобно сравнивать оптимизации до и после правок.

После вызова `startTracker()` и до вызова `stopTracker()` все SQL-запросы сохраняются. Каждый запрос представлен объектом `Bitrix\Main\Diag\SqlTrackerQuery`.

## Границы

- Покрывает: `Bitrix\Main\Diag\SqlTracker` — `startTracker()`, `getTracker()`, `stopTracker()`, `getQueries()`, `SqlTrackerQuery::getSql()` и `getTime()`.
- Не покрывает: визуальную панель отладки, выполнение выборок и настройку соединения.
- Смежное — `@docs/advanced/debug/debug-panel.md`, `@docs/database/sql-tracker.md`, `@docs/database/query-execution/select-queries.md`.

## Параметры

- `$connection->startTracker()` — включает отслеживание запросов.
- `$connection->getTracker()` — возвращает объект трекера с собранными данными.
- `$connection->stopTracker()` — останавливает отслеживание.
- `$tracker->getQueries()` — массив запросов.
- `$query->getSql()` — текст SQL-запроса.
- `$query->getTime()` — время выполнения в секундах.

## Пример

Включение трекинга:

```php
// Получаем соединение с базой данных
$connection = \Bitrix\Main\Application::getConnection();

// Включаем отслеживание запросов
$connection->startTracker();
```

Получение результатов:

```php
// Получаем объект трекера с собранными данными
$tracker = $connection->getTracker();

// Останавливаем отслеживание
$connection->stopTracker();

// Извлекаем все запросы из трекера
$queries = $tracker->getQueries();

// Перебираем все запросы, которые были выполнены в отслеживаемом участке кода
foreach ($queries as $query)
{
    echo 'SQL: ' . $query->getSql() . '<br>';
    echo 'Время: ' . round($query->getTime(), 5) . ' сек.<hr>';
}
```

Анализ запросов при получении списка активных пользователей:

```php
$connection = \Bitrix\Main\Application::getConnection();

$connection->startTracker();

// Выполняем SQL-запрос к таблице пользователей
$result = \Bitrix\Main\UserTable::getList([
    'filter' => ['ACTIVE' => 'Y'],
    'limit' => 5,
])->fetchAll();

$tracker = $connection->getTracker();

$connection->stopTracker();

$queries = $tracker->getQueries();

foreach ($queries as $query)
{
    echo 'SQL: ' . $query->getSql() . '<br>';
    echo 'Время: ' . round($query->getTime(), 5) . ' сек.<hr>';
}
```

## Антипаттерны

### ❌ Трекинг на каждом запросе в production
```php
// ПЛОХО
$connection->startTracker(); // без условия и остановки
```
**Почему плохо:** трекер хранит все запросы в памяти, что увеличивает потребление ресурсов на рабочем сайте.
**Как надо:** включать трекинг только на время диагностики, обязательно вызывать `stopTracker()` и не оставлять его в постоянном коде.

## Чек-лист

- [ ] Трекинг включается только на время диагностики и останавливается `stopTracker()`?
- [ ] В постоянном коде нет вызовов `startTracker()` без условия?
- [ ] Запросы проверены на N+1 и лишние выборки в цикле?
- [ ] Время запросов сравнено до и после оптимизации?

## Связанные разделы

- @docs/advanced/debug/debug-panel.md — визуальная статистика страницы.
- @docs/database/sql-tracker.md — отладка запросов на уровне БД.
- @docs/database/query-execution/select-queries.md — выполнение выборок.
