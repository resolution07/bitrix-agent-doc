---
title: "Чтение записей Highload-блока"
description: "getById, getRow, getList, fetchObject и fetchCollection: выборка записей через динамический ORM-класс."
ai_summary: "getById ищет по первичному ключу и возвращает fetch или fetchObject. getRow возвращает один массив по фильтру. getList принимает select, filter, order, limit, offset, fetchAll собирает все строки, fetchCollection — типизированную коллекцию."
tags: [bitrix, highloadblock, records, getlist, getrow, fetchcollection]
---

# Чтение записей Highload-блока

## Описание

Подключите модуль `highloadblock`, получите описание блока и передайте его
в метод `HighloadBlockTable::compileEntity()`. Метод `getDataClass()` вернет
полное имя динамического класса. Компилировать ORM-объект перед каждой операцией
в одном запросе не нужно.

Метод `getById()` создает запрос по системному идентификатору `ID`. Метод
`fetch()` возвращает массив значений или `false`, если запись не найдена.
Если поиск идет не по первичному ключу, используйте `getRow()` — он возвращает
один массив или `null`.

Метод `getList()` принимает параметры `select`, `filter`, `order`, `limit`
и `offset`. Указывайте только нужные поля и стабильную сортировку.

Фильтр с оператором `=` ищет точное значение. Если поле `UF_CODE` используется
как внешний ключ интеграции, обеспечьте его уникальность на уровне проекта.
Сам вызов `getRow()` не проверяет, существуют ли другие записи с тем же значением.

Метод `fetchObject()` возвращает один ORM-объект или `null`, а `fetchCollection()`
— типизированную коллекцию, которую можно перебрать через `foreach` или
преобразовать методом `collectValues()`.

## Параметры

- `getById($id)->fetch()` — массив или `false`.
- `getRow(['select' => ..., 'filter' => ...])` — массив или `null`.
- `getList($params)` — `DB\Result`.
- `fetch()` — построчное чтение.
- `fetchAll()` — все строки одним массивом.
- `fetchObject()` — ORM-объект или `null`.
- `fetchCollection()` — коллекция объектов.

## Пример

```php
$record = $dataClass::getById($recordId)->fetch();

if (!$record)
{
    throw new \RuntimeException('Запись не найдена');
}
```

```php
$result = $dataClass::getList([
    'select' => ['ID', 'UF_NAME', 'UF_CODE'],
    'filter' => [
        '=UF_ACTIVE' => 1,
        '%UF_NAME' => $search,
    ],
    'order' => [
        'UF_NAME' => 'ASC',
        'ID' => 'ASC',
    ],
    'limit' => 20,
]);

$records = [];

while ($record = $result->fetch())
{
    $records[] = $record;
}
```

```php
$recordCollection = $dataClass::getList([
    'select' => ['ID', 'UF_NAME', 'UF_CODE'],
    'filter' => ['=UF_ACTIVE' => 1],
    'order' => ['ID' => 'ASC'],
])
    ->fetchCollection()
;

foreach ($recordCollection as $recordObject)
{
    $recordId = $recordObject->get('ID');
    $recordName = $recordObject->get('UF_NAME');
}
```

## Антипаттерны

### ❌ `fetchAll()` для большого набора
**Почему плохо:** весь результат собирается в памяти PHP, возможна нехватка памяти.
**Как надо:** читать построчно через `fetch()` или обрабатывать пакетами.

### ❌ Выборка без `limit` и стабильной сортировки
**Почему плохо:** результат не ограничен, а порядок строк между запросами может меняться.
**Как надо:** указывать `limit` и сортировку по `ID` или другому стабильному полю.

## Связанные разделы

- @docs/modules/highloadblocks/records/pagination.md — пагинация и пакеты.
- @docs/modules/highloadblocks/records/write.md — изменение записей.
- @docs/modules/highloadblocks/events/access.md — проверка прав перед чтением.
- @docs/orm/querying-data/getlist-basics.md — общие правила выборки ORM.
