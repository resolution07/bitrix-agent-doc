---
title: "Транзакции в Bitrix Framework"
description: "Работа с транзакциями через Bitrix\\Main\\DB\\Connection: startTransaction, commitTransaction, rollbackTransaction, вложенные транзакции и обработка ошибок."
ai_summary: "Транзакция объединяет операции с БД в единое целое. В Bitrix используют startTransaction(), commitTransaction() и rollbackTransaction() объекта соединения. Вложенный startTransaction создает SAVEPOINT, а rollbackTransaction во вложенной транзакции откатывает до точки сохранения и бросает TransactionException. Транзакции должны быть короткими."
tags: [bitrix, d7, database, transactions, savepoint, connection]
---

# Транзакции в Bitrix Framework

## Описание

Транзакция — это набор операций с базой данных, которые выполняются как единое
целое: либо выполняются все операции, либо не выполняется ни одной. Это
гарантирует целостность данных, даже если несколько процессов работают с базой
одновременно.

Транзакции нужны при сложных изменениях, состоящих из нескольких операций, и
когда важно, чтобы другие процессы не видели промежуточные результаты.
Используйте объект `Bitrix\Main\DB\Connection`; внутри транзакции можно
выполнять SQL-запросы или работать с ORM.

## Границы

- Покрывает: `startTransaction`, `commitTransaction`, `rollbackTransaction`, вложенные транзакции и `TransactionException`.
- Не покрывает: именованные соединения и изменение данных через ORM.
- Смежное — `@docs/database/configuration/extra-connections.md`, `@docs/orm/entity-operations/crud-update-delete.md`.

## Как выбрать

- Изменяется одна запись — транзакция не нужна.
- Несколько связанных изменений — одна транзакция с откатом в `catch`.
- Сущности работают на разных соединениях — транзакция на общем соединении.

## Параметры

- `startTransaction()` — начинает новую транзакцию; все последующие операции
  входят в нее до завершения.
- `commitTransaction()` — подтверждает транзакцию и применяет изменения.
- `rollbackTransaction()` — отменяет транзакцию и все изменения в ее рамках.

## Пример

```php
$db = \Bitrix\Main\Application::getConnection();

try
{
    $db->startTransaction();

    // Пример SQL-запроса
    $db->queryExecute(
        "UPDATE my_table SET active = '".\$db->getSqlHelper()->forSql('N')."' WHERE age > ".(int)0
    );

    // Пример изменения через ORM
    \Bitrix\Main\SiteTable::update('s1', ['ACTIVE' => 'N']);

    $db->commitTransaction();
}
catch (Throwable $e)
{
    $db->rollbackTransaction();
    throw $e;
}
```

Вложенные транзакции: `startTransaction()` внутри другой транзакции создает
точку сохранения `SAVEPOINT`, `commitTransaction()` во вложенной транзакции
ничего не сохраняет в БД, а `rollbackTransaction()` делает частичный откат до
точки сохранения и выбрасывает `TransactionException`.

```php
use Bitrix\Main\Application;
use Bitrix\Main\DB\Connection;
use Bitrix\Main\DB\SqlExpression;
use Bitrix\Main\DB\TransactionException;

// Функция обновления счетов
function updateAccounts(int $userId, Connection $db)
{
    try
    {
        $db->startTransaction();
        // Ваш код изменения данных
        $db->commitTransaction();
    }
    catch (Throwable $e)
    {
        $db->rollbackTransaction();
        throw $e;
    }
}

// Функция обновления заказов
function updateOrders(int $userId, Connection $db)
{
    try
    {
        $db->startTransaction();
        // Ваш SQL-запрос
        $db->commitTransaction();
    }
    catch (Throwable $e)
    {
        $db->rollbackTransaction();
        throw $e;
    }
}

// Основная транзакция
$db = Application::getConnection();

try
{
    $db->startTransaction();

    updateOrders($userId, $db);    // Вложенная транзакция
    updateAccounts($userId, $db);  // Вложенная транзакция

    $db->commitTransaction();
}
catch (TransactionException $e)
{
    // Если ошибка во вложенной транзакции
    $db->rollbackTransaction();  // Откатываем все
}
catch (Throwable $e)
{
    $db->rollbackTransaction();
    throw $e;
}
```

## Антипаттерны

### ❌ Долгие транзакции

**Почему плохо:** долгие транзакции увеличивают риск взаимных блокировок,
каскадных откатов и аварийного завершения операций.
**Как надо:** делать транзакции короткими и не выполнять в них длительные
операции.

### ❌ Откат во вложенных транзакциях

**Почему плохо:** это усложняет логику и делает поведение зависимым от уровня
вложенности; условия отката размазываются по коду.
**Как надо:** откатывать основную транзакцию целиком; условия отката должен
определять код основной транзакции.

### ❌ Транзакция без учета `getConnectionName()`

**Почему плохо:** если ORM-объект переопределяет соединение через
`DataManager::getConnectionName`, транзакция действует только в рамках этого
соединения, и часть изменений останется вне транзакции.
**Как надо:** начинать транзакцию на том соединении, которое используют все
участвующие сущности.

## Чек-лист

- [ ] Транзакция открыта и закрыта в `try`/`catch` с откатом?
- [ ] Транзакция короткая и не содержит длительных операций?
- [ ] Откат выполняется на основной транзакции, а не на вложенной?
- [ ] Учтено, что ORM-класс может использовать другое соединение через `getConnectionName()`?
- [ ] Исключение после отката пробрасывается дальше?

## Связанные разделы

- @docs/database/configuration/extra-connections.md — именованные соединения и `getConnectionName()`.
- @docs/database/query-execution/select-queries.md — выполнение запросов.
- @docs/orm/entity-operations/crud-update-delete.md — изменение данных через ORM.
