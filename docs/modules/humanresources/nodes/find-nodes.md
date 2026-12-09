---
title: "Поиск узлов по идентификаторам и кодам доступа"
description: "Методы findAll, findAllByIds, findAllByAccessCodes и getNodeIdsByAccessCodes: пагинация, фильтры и преобразование кодов доступа."
ai_summary: "findAll возвращает страницу узлов структуры и требует structureId. findAllByIds фильтрует по nodeIds, findAllByAccessCodes — по кодам. getNodeIdsByAccessCodes преобразует коды в int[]. Пустая коллекция означает отсутствие совпадений."
tags: [bitrix, humanresources, nodes, pagination, access-code]
---

# Поиск узлов по идентификаторам и кодам доступа

## Описание

Методы этого раздела ищут узлы по идентификаторам, кодам доступа, названию, внешнему идентификатору или пользователю. Они возвращают коллекцию `Bitrix\HumanResources\Item\Collection\NodeCollection`; пустая коллекция означает, что подходящих узлов нет.

`findAll()` возвращает страницу узлов выбранной структуры. Метод требует `structureId`; по умолчанию `limit` равен `100`, `offset` — `0`. Для постраничного обхода увеличивайте `offset` на значение `limit` после каждой страницы и завершайте пагинацию, когда элементов стало меньше `limit`.

`findAllByIds()` получает несколько узлов по внутренним идентификаторам. Пустой массив возвращает пустую коллекцию. Фильтры структуры, типа, действия и активности могут исключить часть запрошенных узлов, поэтому количество переданных идентификаторов не равно размеру результата.

`findAllByAccessCodes()` преобразует коды в идентификаторы, применяет фильтры и возвращает коллекцию. Если массив содержит код неподдерживаемого формата, метод выбрасывает `\InvalidArgumentException`.

`getNodeIdsByAccessCodes()` преобразует коды в массив `int[]`. Для кодов узлов структуры идентификатор берется из числовой части, для кодов подразделений классического API используется таблица соответствий.

## Границы

- Покрывает: `findAll()`, `findAllByIds()`, `findAllByAccessCodes()`, `getNodeIdsByAccessCodes()` и их пагинацию.
- Не покрывает: получение одного узла по коду доступа и поиск по названию.
- Смежное — `@docs/modules/humanresources/nodes/single-node.md`: один узел по коду; `@docs/modules/humanresources/nodes/find-by-name-and-xmlid.md`: поиск по названию.

## Как выбрать

- Нужна страница узлов структуры — `findAll()` с обязательным `structureId`.
- Нужны узлы по идентификаторам — `findAllByIds()`.
- Нужны узлы по кодам доступа — `findAllByAccessCodes()` или `getNodeIdsByAccessCodes()`.

## Параметры

- `structureId` — идентификатор структуры; для `findAll()` обязателен.
- `nodeIds` — внутренние идентификаторы узлов.
- `accessCodes` — коды доступа вида `SN15`.
- `nodeTypes` — типы узлов выборки.
- `structureAction`, `activeFilter` — доступное действие и активность.
- `limit`, `offset` — размер и смещение страницы.

## Пример

```php
$structureId = 2;
$limit = 50;
$offset = 0;

do
{
    $page = $nodeService->findAll(
        // Идентификатор структуры компании
        structureId: $structureId,
        nodeTypes: [\Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT],
        limit: $limit,
        offset: $offset,
    );

    foreach ($page as $node)
    {
        echo $node->id . ': ' . $node->name . PHP_EOL;
    }

    $offset += $limit;
}
while ($page->count() === $limit);
```

```php
$structureId = 2;

$nodes = $nodeService->findAllByIds(
    // Внутренние идентификаторы узлов
    nodeIds: [15, 27, 31],
    // Идентификатор структуры компании
    structureId: $structureId,
    nodeTypes: [\Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT],
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

```php
$structureId = 2;

$nodes = $nodeService->findAllByAccessCodes(
    // Коды доступа узлов
    accessCodes: ['SN15', 'SN27'],
    // Идентификатор структуры компании
    structureId: $structureId,
    nodeTypes: [\Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT],
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

```php
// Коды доступа узлов
$nodeIds = $nodeService->getNodeIdsByAccessCodes(['SN15', 'SN27']);
// [15, 27]
```

## Антипаттерны

### ❌ Сравнение числа переданных идентификаторов с размером коллекции
**Почему плохо:** фильтры типа, активности и доступа могут исключить часть узлов, и результат окажется меньше ожидаемого без ошибки.
**Как надо:** проверять наличие конкретного узла через `getItemById()` или `containsNodeWithId()`.

### ❌ Обход без пагинации
**Почему плохо:** `findAll()` возвращает только страницу, поэтому неполный результат выглядит как отсутствие данных.
**Как надо:** увеличивать `offset` на `limit` и завершать цикл по количеству элементов страницы.

### ❌ Использование числовой части кода `D`/`DR` как ID
**Почему плохо:** для классических кодов число может не совпадать с идентификатором узла.
**Как надо:** применять `getNodeIdsByAccessCodes()`.

## Чек-лист

- [ ] `structureId` передан в `findAll()`?
- [ ] Пагинация увеличивает `offset` на `limit` и завершается по количеству элементов?
- [ ] Размер коллекции не сравнивается с числом переданных идентификаторов?
- [ ] Коды `D` и `DR` преобразуются через `getNodeIdsByAccessCodes()`?
- [ ] `InvalidArgumentException` для неподдерживаемого кода обработан?

## Связанные разделы

- @docs/modules/humanresources/nodes/single-node.md — получение узла по коду доступа.
- @docs/modules/humanresources/nodes/find-by-name-and-xmlid.md — поиск по названию и xmlId.
