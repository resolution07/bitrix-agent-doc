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

## Границы

- Покрывает: `SqlTracker` — `startTracker`, `getQueries`, `getCounter`, `getTime`, `setDepthBackTrace`, `startFileLog` и `stopFileLog`.
- Не покрывает: поиск медленных запросов в мониторе производительности и настройку репликации.
- Смежное — `@docs/database/query-execution/select-queries.md`, `@docs/performance/query-optimization/indexes.md`.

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

## Чек-лист

- [ ] Трекинг запускается через `Application::getConnection()->startTracker()`?
- [ ] Глубина стека задана через `setDepthBackTrace()`, если нужен контекст вызова?
- [ ] Для поиска медленных запросов `getQueries()` сортируется по `getTime()`?
- [ ] Запись в файл закрывается вызовом `stopFileLog()`?
- [ ] Трекинг не остается включенным в продуктивном коде?

## Связанные разделы

- @docs/database/query-execution/select-queries.md — выполнение запросов и параметр binds.
- @docs/performance/query-optimization/indexes.md — поиск медленных запросов через монитор производительности.
- @docs/performance/replication/overview-and-setup.md — getNode() и ноды кластера.
