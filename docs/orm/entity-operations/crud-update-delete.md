---
title: "ORM D7: обновление и удаление записей"
description: "Методы update, updateMulti, delete и deleteByFilter: первичный ключ, getAffectedRowsCount, поведение при отсутствующей записи, трейт DeleteByFilterTrait."
ai_summary: "update($primary, $fields) возвращает UpdateResult; getAffectedRowsCount() показывает измененные строки. delete() возвращает DeleteResult и не сообщает, была ли запись. Массовое удаление по фильтру — DeleteByFilterTrait и deleteByFilter()."
tags: [bitrix, d7, orm, update, delete, datamanager]
---

# ORM D7: обновление и удаление записей

## Описание

Метод `update` принимает первичный ключ записи и массив новых значений;
`update` и `updateMulti` возвращают объект `Bitrix\Main\ORM\Data\UpdateResult`.
После проверки результата через `isSuccess()` метод `getAffectedRowsCount()`
показывает, сколько строк фактически изменил успешный SQL-запрос.

`update` не проверяет, есть ли запись с таким первичным ключом: для
несуществующего ключа результат успешный, а `getAffectedRowsCount()` возвращает
`0`. В MySQL счетчик учитывает только строки, где значения изменились, поэтому
запись того же значения тоже вернет `0`. Ключи массива, которых нет в карте
полей, ORM отбрасывает без ошибки: опечатка в имени поля не вызовет ошибку, но и
поле не изменится.

`updateMulti` обновляет несколько записей одним набором значений: принимает
массив первичных ключей и массив новых значений. Параметр `$ignoreEvents`
работает так же, как в `addMulti()`.

Метод `delete` удаляет запись по первичному ключу и возвращает
`Bitrix\Main\ORM\Data\DeleteResult`. Он также не проверяет существование записи,
а метода `getAffectedRowsCount()` у `DeleteResult` нет. Чтобы удалять записи по
фильтру, подключите к классу сущности
`Bitrix\Main\ORM\Data\Internal\DeleteByFilterTrait` — после этого станет доступен
`deleteByFilter()`.

## Границы

- Покрывает: `update()`, `updateMulti()`, `delete()`, `getAffectedRowsCount()` и `DeleteByFilterTrait` с `deleteByFilter()`.
- Не покрывает: добавление записей, события `OnBeforeUpdate` и `OnBeforeDelete`.
- Смежное — `@docs/orm/entity-operations/crud-add.md`, `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Если нужно узнать, изменилась ли запись — проверять `getAffectedRowsCount()`.
- Если нужно массовое удаление по фильтру — `deleteByFilter()` через `DeleteByFilterTrait`.

## Пример

```php
use Bitrix\Main\Type\Date;

$result = BookTable::update($id, [
    'PUBLISH_DATE' => new Date('2002-11-15', 'Y-m-d'),
]);

if ($result->isSuccess())
{
    echo $result->getAffectedRowsCount();
}
else
{
    var_dump($result->getErrorMessages());
}
```

```php
$result = BookTable::update($id, [
    'TITLE' => 'Refactoring',
]);

if (!$result->isSuccess())
{
    var_dump($result->getErrorMessages());
}
elseif ($result->getAffectedRowsCount() === 0)
{
    // Записи с таким ID нет или значения не изменились
}
```

```php
$result = BookTable::updateMulti(
    [$firstBookId, $secondBookId],
    ['READERS_COUNT' => 0],
    true
);

if ($result->isSuccess())
{
    echo $result->getAffectedRowsCount();
}
else
{
    var_dump($result->getErrorMessages());
}
```

```php
$result = BookTable::delete($id);
if ($result->isSuccess())
{
    echo "Deleted";
}
else
{
    var_dump($result->getErrorMessages());
}
```

Для составного ключа передайте массив со значениями всех частей ключа:

```php
$result = StoreBookTable::delete([
    'BOOK_ID' => $bookId,
    'STORE_ID' => $storeId,
]);
```

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Data\Internal\DeleteByFilterTrait;

class BookTable extends DataManager
{
    use DeleteByFilterTrait;

    // getTableName() и getMap() — как в статье «Концепция ORM»
}
```

```php
BookTable::deleteByFilter([
    '<READERS_COUNT' => 1,
]);
```

## Антипаттерны

### ❌ Ожидание ошибки при обновлении несуществующей записи
**Почему плохо:** `update` возвращает успешный результат, а
`getAffectedRowsCount()` — `0`; код считает операцию выполненной.
**Как надо:** проверять `getAffectedRowsCount() === 0` отдельно и при
необходимости сначала получать запись через `getByPrimary()`.

### ❌ Удаление всех записей через deleteByFilter с пустым фильтром
**Почему плохо:** `deleteByFilter()` не удаляет записи по пустому фильтру;
попытка «очистить таблицу» так не сработает.
**Как надо:** для полной очистки использовать отдельный сценарий очистки
таблицы.

## Чек-лист

- [ ] После `update()` проверяется `getAffectedRowsCount()`?
- [ ] Для составного ключа передан массив со всеми частями ключа?
- [ ] `deleteByFilter()` не используется с пустым фильтром?
- [ ] `DeleteByFilterTrait` подключён к классу сущности?
- [ ] Опечатки в именах полей проверены, так как ORM их молча отбрасывает?

## Связанные разделы

- @docs/orm/entity-operations/crud-add.md — добавление записей.
- @docs/orm/entity-operations/events-and-handlers.md — события `OnBeforeUpdate`, `OnBeforeDelete`.
