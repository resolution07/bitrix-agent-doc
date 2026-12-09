---
title: "Параметр $binds при выполнении запросов"
description: "Необязательный массив $binds в query, queryScalar и queryExecute: назначение, зависимость от драйвера, prepareUpdate и отсутствие защиты от SQL-инъекций."
ai_summary: "query(), queryScalar() и queryExecute() принимают необязательный массив $binds после SQL-строки. Его обработка зависит от драйвера: Oracle использует его для CLOB, MySQL и PostgreSQL передают в SQL-трекер, но не подставляют значения. $binds не защищает от SQL-инъекций — для значений используют SqlExpression или forSql()."
tags: [bitrix, d7, database, binds, query, sqlhelper]
---

# Параметр `$binds` при выполнении запросов

## Описание

Методы `query()`, `queryScalar()` и `queryExecute()` принимают необязательный
массив `$binds` после SQL-строки. Он передает драйверу дополнительные данные
для привязки значений. Обработка массива зависит от драйвера: например, драйвер
Oracle использует его для записи текстовых данных в CLOB-поля.

В MySQL и PostgreSQL метод `prepareUpdate()` возвращает пустой массив привязок.
Значения уже входят в SQL-фрагмент. Драйверы этих СУБД передают `$binds` в
SQL-трекер, но не используют его для подстановки значений в запрос.

## Границы

- Покрывает: необязательный массив `$binds` в `query()`, `queryScalar()`, `queryExecute()`, поведение драйверов и `prepareUpdate()`.
- Не покрывает: построение SELECT-запросов и плейсхолдеры `SqlExpression`.
- Смежное — `@docs/database/query-execution/select-queries.md`, `@docs/database/sql-helper-and-expression/sqlexpression-placeholders.md`.

## Как выбрать

- Нужны значения в запросе — `SqlExpression` с плейсхолдерами.
- Нужна строка из пользовательского ввода — `SqlHelper::forSql()`.

## Параметры

- `$sql` — текст SQL-запроса.
- `$binds` — необязательный массив привязок, формат зависит от драйвера.
- `SqlHelper::prepareUpdate()` — возвращает SQL-фрагмент и массив привязок.

## Пример

Передайте в `queryExecute()` массив привязок, который вернул
`SqlHelper::prepareUpdate()` вместе с SQL-фрагментом:

```php
$helper = $db->getSqlHelper();
[$update, $binds] = $helper->prepareUpdate('b_user', ['ACTIVE' => 'Y']);
$sql = 'UPDATE ' . $helper->quote('b_user') . ' SET ' . $update
    . ' WHERE ' . $helper->quote('ID') . ' = 1';

$db->queryExecute($sql, $binds);
```

## Антипаттерны

### ❌ Использование `$binds` как защиты от SQL-инъекций

**Почему плохо:** параметр `$binds` не обеспечивает защиту от SQL-инъекций: в
MySQL и PostgreSQL он не подставляет значения в запрос, а лишь передается
драйверу. Передавать значения для плейсхолдеров `?` или `:name` через него
нельзя.
**Как надо:** использовать типизированные плейсхолдеры `SqlExpression` или
экранирование через `SqlHelper::forSql()`.

### ❌ Расчет на единое поведение `$binds` во всех СУБД

**Почему плохо:** обработка массива зависит от драйвера; код, работающий на
Oracle, может не дать того же эффекта на MySQL или PostgreSQL.
**Как надо:** строить переносимый SQL через `SqlExpression` и методы
`SqlHelper`.

## Чек-лист

- [ ] `$binds` не используется как защита от SQL-инъекций?
- [ ] Значения передаются через `SqlExpression` или `forSql()`?
- [ ] Массив привязок из `prepareUpdate()` передается вместе с SQL-фрагментом?
- [ ] Код не рассчитывает на одинаковую обработку `$binds` в разных СУБД?

## Связанные разделы

- @docs/database/query-execution/select-queries.md — выполнение SELECT-запросов.
- @docs/database/sql-helper-and-expression/sqlexpression-placeholders.md — плейсхолдеры `SqlExpression`.
- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — экранирование через `forSql()`.
