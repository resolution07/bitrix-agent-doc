---
title: "ORM D7: добавление записей и проверка результата"
description: "Методы add и addMulti в ORM D7: массив значений по карте полей, getId, составной ключ, отключение событий через ignoreEvents и обязательная проверка результата."
ai_summary: "add($fields) возвращает AddResult: getId() дает первичный ключ (или массив для составного), ошибки — isSuccess() и getErrorMessages(). addMulti() с вторым аргументом true отключает обработчики событий. Ошибки БД приходят как SqlQueryException."
tags: [bitrix, d7, orm, add, addmulti, datamanager]
---

# ORM D7: добавление записей и проверка результата

## Описание

Сущность ORM связывает PHP-класс с таблицей базы данных. Через класс-наследник
`DataManager` можно добавлять, обновлять и удалять записи, проверять результат
операции и подключать обработчики событий. Правила работы с записью остаются в
одном классе: карта полей описывает структуру данных, методы выполняют операции,
события позволяют изменить или проверить данные в нужный момент.

Метод `add` принимает массив значений, где ключи совпадают с именами полей в
карте ORM-класса, и возвращает объект `Bitrix\Main\ORM\Data\AddResult`. Чтобы
получить идентификатор созданной записи, используйте `getId()`. Если у сущности
составной ключ, `getId()` вернет массив значений ключа.

В объект результата попадают ошибки проверки данных: валидаторов, обязательных
полей и обработчиков событий. Ошибки базы данных, например отсутствие таблицы или
колонки, в результат не попадают: метод выбрасывает исключение
`Bitrix\Main\DB\SqlQueryException`, поэтому такой вызов оборачивают в
`try ... catch`.

Перед вызовом убедитесь, что таблица из `getTableName()` создана в базе.

## Границы

- Покрывает: `add($fields)`, `addMulti()`, `getId()`, составной ключ, `$ignoreEvents` и проверку `AddResult`.
- Не покрывает: обновление и удаление записей, регистрацию обработчиков событий.
- Смежное — `@docs/orm/entity-operations/crud-update-delete.md`, `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Если добавляется одна запись — `add()`.
- Если добавляется набор записей — `addMulti()`, при необходимости с отключением событий.
- Если возможны ошибки БД — обернуть вызов в `try ... catch` с `SqlQueryException`.

## Параметры

- `$fields` — значения полей по карте ORM-класса.
- `addMulti(array $rows, bool $ignoreEvents = false)` — массовое добавление;
  `true` отключает обработчики событий.

Для полей с типами `DateField` и `DatetimeField` передавайте объекты
`Bitrix\Main\Type\Date` и `Bitrix\Main\Type\DateTime`: строка с датой не
принимается. Формат строки указывайте вторым аргументом конструктора, например
`'Y-m-d'`, иначе строка разбирается по формату даты сайта.

## Пример

```php
$result = BookTable::add([
    'ISBN' => '978-0321127426',
    'TITLE' => 'Patterns of Enterprise Application Architecture',
    'PUBLISH_DATE' => new \Bitrix\Main\Type\Date('2002-11-15', 'Y-m-d'),
]);

if ($result->isSuccess())
{
    // ID понадобится для последующего update, delete или выборки записи.
    $id = $result->getId();
}
```

```php
$result = BookTable::addMulti([
    [
        'ISBN' => '9780321127426',
        'TITLE' => 'Patterns of Enterprise Application Architecture',
        'PUBLISH_DATE' => new \Bitrix\Main\Type\Date('2002-11-15', 'Y-m-d'),
    ],
    [
        'ISBN' => '9780134757599',
        'TITLE' => 'Refactoring',
        'PUBLISH_DATE' => new \Bitrix\Main\Type\Date('2018-11-20', 'Y-m-d'),
    ],
], true);

if (!$result->isSuccess())
{
    var_dump($result->getErrorMessages());
}
```

В примере с `addMulti` события отключены, поэтому обработчик `onBeforeAdd`,
убирающий дефисы из ISBN, не вызывается: ISBN передан без дефисов, иначе
значение не пройдет валидатор `/^\d{13}$/`.

## Антипаттерны

### ❌ Игнорирование результата операции
**Почему плохо:** если операция завершилась с ошибкой, а результат никто не
проверил, объект результата при уничтожении выдает предупреждение
`E_USER_WARNING` с текстом ошибок; ошибка остается незамеченной.
**Как надо:** всегда проверять результат через `isSuccess()`, `getErrors()` или
`getErrorMessages()`.

### ❌ Передача строки вместо объекта Date
**Почему плохо:** поле `DateField`/`DatetimeField` не примет строку с датой в
`add()` и `update()`.
**Как надо:** передавать `new \Bitrix\Main\Type\Date('2002-11-15', 'Y-m-d')`.

## Чек-лист

- [ ] Результат проверяется через `isSuccess()` и `getErrorMessages()`?
- [ ] Для `DateField` и `DatetimeField` переданы объекты `Date` и `DateTime`?
- [ ] Таблица из `getTableName()` создана до вызова `add()`?
- [ ] `$ignoreEvents = true` передан осознанно?
- [ ] Вызов обёрнут в `try ... catch` для `SqlQueryException`?

## Связанные разделы

- @docs/orm/entity-operations/crud-update-delete.md — обновление и удаление.
- @docs/orm/entity-operations/events-and-handlers.md — события ORM.
