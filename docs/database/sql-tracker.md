---
title: "Отладка SQL-запросов: Bitrix\\Main\\Diag\\SqlTracker"
description: "Класс SqlTracker для отладки и анализа SQL-запросов: запуск трекинга, получение времени выполнения, стека вызовов и binds, запись лога в файл, поиск самых медленных запросов."
ai_summary: "SqlTracker замеряет время выполнения SQL-запросов, собирает стек вызовов и параметры binds. Трекинг запускается методом startTracker соединения, результаты читаются через getQueries(), лог пишется в файл методами startFileLog/stopFileLog."
tags: [bitrix, d7, database, sql-tracker, debugging, diagnostics]
---

# Отладка SQL-запросов: Bitrix\Main\Diag\SqlTracker

## Описание

Класс `Bitrix\Main\Diag\SqlTracker` используется для отладки и анализа
SQL-запросов:

- замеряет время выполнения,
- собирает стек вызовов,
- сохраняет параметры запросов `binds`.

Трекинг автоматически останавливается при завершении скрипта.

Используйте трекер, когда нужно найти медленные запросы, лишние обращения в цикле (N+1) или убедиться, что ORM не выполняет неожиданных выборок. Каждый запрос представлен объектом `Bitrix\Main\Diag\SqlTrackerQuery`.

## Границы

- Покрывает: `SqlTracker` — `startTracker`, `getTracker`, `stopTracker`, `getQueries`, `getCounter`, `getTime`, `setDepthBackTrace`, `startFileLog`, `stopFileLog` и `SqlTrackerQuery`.
- Не покрывает: поиск медленных запросов в мониторе производительности, визуальную панель отладки и настройку репликации. Смежное: `@docs/advanced/debug/debug-panel.md` — визуальная статистика; `@docs/database/query-execution/select-queries.md` — выполнение запросов и `binds`.

## Как выбрать

- Нужен новый замер — `startTracker(true)`.
- Нужно продолжить текущий замер — `startTracker(false)`.
- Нужен лог в файл — `startFileLog()` и `stopFileLog()`.

## Параметры

Метод `startTracker` запускает трекинг:

```php
$tracker = \Bitrix\Main\Application::getConnection()->startTracker(true);
```

- `true` — начинает новый трекинг и прерывает предыдущий.
- `false` — продолжает текущий трекинг.
- `$connection->getTracker()` — возвращает объект трекера с собранными данными.
- `$connection->stopTracker()` — останавливает отслеживание.
- `SqlTrackerQuery::getSql()` и `getTime()` — текст запроса и время выполнения.

Дополнительные методы:

- Получить общее количество запросов:

  ```php
  $count = $tracker->getCounter();
  ```

- Получить общее время выполнения:

  ```php
  $totalTime = $tracker->getTime();
  ```

- Управлять глубиной стека:

  ```php
  $tracker->setDepthBackTrace(10); // Установить глубину стека
  $depth = $tracker->getDepthBackTrace(); // Получить текущую глубину
  ```

Методы объекта запроса в `getQueries()`:

- `getNode()` — возвращает `null`, если БД не кластеризована.
- `getBinds()` — содержит параметры, переданные в `Connection::query()`.

## Пример

Выполнить запрос:

```php
// Пример явного SQL-запроса
\Bitrix\Main\Application::getConnection()->query("UPDATE b_user SET NAME='Test' WHERE ID=1");
```

Получить результат:

```php
foreach ($tracker->getQueries() as $query)
{
    print_r([
        $query->getSql(),      // текст запроса
        $query->getTime(),     // время в секундах
        $query->getTrace(),   // стек вызовов
        $query->getNode(),    // ID ноды кластера или null
        $query->getBinds(),  // параметры запроса
    ]);
}
```

**Пример.** Выбрать три самых медленных запроса.

```php
$queries = $tracker->getQueries();
usort($queries, fn($a, $b) => $b->getTime() <=> $a->getTime());
$slowestQueries = array_slice($queries, 0, 3); // Получаем три самых медленных запроса
```

**Пример.** Проверить, не порождает ли ORM лишние запросы в цикле (N+1).

```php
$connection = \Bitrix\Main\Application::getConnection();

$connection->startTracker();

$items = \Bitrix\Iblock\ElementTable::getList([
    'filter' => ['=IBLOCK_ID' => 5],
    'limit' => 5,
])->fetchAll();

$tracker = $connection->getTracker();
$connection->stopTracker();

foreach ($tracker->getQueries() as $query)
{
    echo $query->getSql() . ' — ' . round($query->getTime(), 5) . ' сек.';
}
```

Записать лог трекера в файл можно с помощью методов `startFileLog` и
`stopFileLog`:

```php
// Запускаем трекинг
$tracker = \Bitrix\Main\Application::getConnection()->startTracker(true);

// Указываем путь к файлу лога
$logPath = $_SERVER['DOCUMENT_ROOT'].'/upload/sql_queries.log';

// Начинаем запись логов в файл
$tracker->startFileLog($logPath);

// Получаем объект соединения с БД
$connection = \Bitrix\Main\Application::getConnection();

// Выполняем SQL-запросы. Они будут записаны в лог
$connection->query("SELECT * FROM b_file");
$connection->query("SELECT * FROM b_module_to_module");

// Останавливаем запись логов
$tracker->stopFileLog();
```

## Антипаттерны

### ❌ Трекинг на каждом запросе в production
```php
// ПЛОХО
$connection->startTracker(); // без условия и остановки
```
**Почему плохо:** трекер хранит все запросы в памяти, что увеличивает потребление ресурсов на рабочем сайте.
**Как надо:** включать трекинг только на время диагностики, обязательно вызывать `stopTracker()` и не оставлять его в постоянном коде.

### ❌ Поиск медленных запросов без сортировки
**Почему плохо:** `getQueries()` возвращает запросы в порядке выполнения, и самый дорогой теряется среди сотни быстрых.
**Как надо:** сортировать по `getTime()` и смотреть первые несколько запросов.

## Чек-лист

- [ ] Трекинг запускается через `Application::getConnection()->startTracker()`?
- [ ] Глубина стека задана через `setDepthBackTrace()`, если нужен контекст вызова?
- [ ] Для поиска медленных запросов `getQueries()` сортируется по `getTime()`?
- [ ] Проверено, что ORM не выполняет запросы в цикле (N+1)?
- [ ] Запись в файл закрывается вызовом `stopFileLog()`?
- [ ] Трекинг не остается включенным в продуктивном коде?

## Связанные разделы

- @docs/database/query-execution/select-queries.md — выполнение запросов и параметр binds.
- @docs/performance/query-optimization/indexes.md — поиск медленных запросов через монитор производительности.
- @docs/performance/replication/overview-and-setup.md — getNode() и ноды кластера.
