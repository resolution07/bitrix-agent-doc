---
title: "Получение одного узла"
description: "Методы getById, getByAccessCode и getRootNode сервиса NodeService: параметры, формат кодов доступа и проверка результата."
ai_summary: "getById принимает nodeId, needDepth и structureAction. getByAccessCode работает с префиксами SN, SNT, SNTR, SND, SNDR, D и DR. getRootNode начинает обход дерева. Все методы возвращают Node или null."
tags: [bitrix, humanresources, nodes, access-code, root-node]
---

# Получение одного узла

## Описание

Получайте один узел по известному идентификатору или коду доступа. Если нужно начать обход дерева, получите корневой узел. Каждый метод этого раздела возвращает объект `Bitrix\HumanResources\Item\Node` или `null`.

`getById()` принимает внутренний идентификатор узла, признак загрузки глубины `needDepth` и действие `structureAction`, доступность которого нужно проверить. Если параметр действия задан, значение `null` означает не только отсутствие узла, но и ограниченный доступ.

`getByAccessCode()` используют, когда известен код доступа, но неизвестен внутренний идентификатор. Код состоит из префикса и идентификатора:

- `SN` — узел структуры;
- `SNT` — команда;
- `SNTR` — рекурсивный код команды;
- `SND` — подразделение;
- `SNDR` — рекурсивный код подразделения;
- `D` и `DR` — коды подразделений классического API, сервис преобразует их через таблицу соответствий.

`getRootNode()` возвращает корневой узел структуры. Если не передать `structureId` или передать `null`, метод обратится к структуре по умолчанию.

## Границы

- Покрывает: `getById()`, `getByAccessCode()`, `getRootNode()` и формат кодов доступа `SN`, `SNT`, `SND`, `D`, `DR`.
- Не покрывает: множественные выборки по кодам и обработку исключений сервиса.
- Смежное — `@docs/modules/humanresources/nodes/find-nodes.md`: выборки по кодам; `@docs/modules/humanresources/nodes/configure-query.md`: параметры доступа.

## Как выбрать

- Известен внутренний идентификатор — `getById()`.
- Известен только код доступа — `getByAccessCode()`.
- Нужна точка старта обхода — `getRootNode()` с `structureId`.

## Параметры

- `nodeId` — внутренний идентификатор узла.
- `needDepth` — загрузить глубину в свойство `depth`; по умолчанию `false`.
- `structureAction` — проверяемое действие; по умолчанию `null`.
- `accessCode` — код доступа вида `SN15`.
- `structureId` — идентификатор структуры для `getRootNode()`.

## Пример

```php
// Идентификатор узла из структуры компании
$nodeId = 15;

$node = $nodeService->getById(
    // Внутренний идентификатор узла
    nodeId: $nodeId,
    needDepth: true,
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);

if ($node === null)
{
    throw new \RuntimeException('Узел отсутствует или доступ ограничен');
}

echo $node->name . ', глубина: ' . $node->depth;
```

```php
$node = $nodeService->getByAccessCode(
    // Код доступа узла
    accessCode: 'SN15',
);

if ($node === null)
{
    throw new \RuntimeException('Узел не найден');
}
```

```php
// Идентификатор структуры
$structureId = 2;

$rootNode = $nodeService->getRootNode(structureId: $structureId);

if ($rootNode === null)
{
    throw new \RuntimeException('Корневая структура отсутствует');
}
```

## Антипаттерны

### ❌ Передача числовой части кода `D` как идентификатора узла
```php
// ПЛОХО: для D и DR число может не совпадать с ID узла
$nodeId = (int)substr($accessCode, 1);
$node = $nodeService->getById($nodeId);
```
**Почему плохо:** коды подразделений классического API преобразуются через таблицу соответствий, поэтому числовая часть не равна идентификатору узла.
**Как надо:** использовать `getByAccessCode()` или `getNodeIdsByAccessCodes()`.

### ❌ Игнорирование `structureAction` при проверке доступа
**Почему плохо:** без параметра метод вернет узел, даже если действие пользователю недоступно, и проверка прав окажется неполной.
**Как надо:** передавать `structureAction` и отдельно обрабатывать `null` как отказ в доступе.

## Чек-лист

- [ ] `structureAction` передан, если нужна проверка доступа?
- [ ] `null` обрабатывается как отсутствие узла или отказ в доступе?
- [ ] Код `D` или `DR` не разбирается вручную в идентификатор?
- [ ] `needDepth: true` задан, если используется `$node->depth`?
- [ ] `structureId` передан в `getRootNode()`, а не оставлен по умолчанию?

## Связанные разделы

- @docs/modules/humanresources/nodes/find-nodes.md — выборки по кодам доступа.
- @docs/modules/humanresources/nodes/errors.md — исключения сервиса.
- @docs/modules/humanresources/nodes/configure-query.md — параметры доступа и активности.
