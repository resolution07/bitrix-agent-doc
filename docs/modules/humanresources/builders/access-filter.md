---
title: "Фильтр доступа NodeAccessFilter"
description: "Ограничение выборки билдера правами пользователя: действие, пользователь и допустимые уровни разрешения, обязательный тип узла."
ai_summary: "NodeAccessFilter передают в параметр accessFilter объекта NodeFilter. Нужны action, userId (null — текущий) и allowedLevels. Без entityTypeFilter метод prepareFilter выбрасывает ArgumentException."
tags: [bitrix, humanresources, builders, access, permissions]
---

# Фильтр доступа NodeAccessFilter

## Описание

Чтобы ограничить выборку правами пользователя, передайте объект `NodeAccessFilter` в параметр `accessFilter` объекта `NodeFilter`. Фильтр оставит узлы, для которых пользователю разрешено указанное действие.

Параметры `NodeAccessFilter`:

- `action` — действие, право на которое нужно проверить;
- `userId` — пользователь для проверки; `null` означает текущего пользователя;
- `allowedLevels` — допустимые уровни разрешения; при `null` используется стандартный набор уровней фильтра.

Для фильтра доступа необходимо задать `entityTypeFilter` в объекте `NodeFilter`. Без типа узла метод `prepareFilter()` выбрасывает исключение `Bitrix\Main\ArgumentException`.

Если для запрошенных типов узлов нет доступного условия, `get()` возвращает `null`, а `getAll()` — пустую коллекцию. Такой результат не позволяет отличить отсутствие прав от отсутствия совпадений. Если это важно для сценария, проверяйте права отдельно.

## Границы

- Покрывает: `NodeAccessFilter` в параметре `accessFilter` — `action`, `userId`, `allowedLevels`, обязательный `entityTypeFilter`.
- Не покрывает: остальные условия `NodeFilter` и диагностику пустых результатов.
- Смежное — `@docs/modules/humanresources/builders/node-filter.md`: параметры фильтра узлов; `@docs/modules/humanresources/performance/diagnostics.md`: разбор пустых результатов.

## Как выбрать

- Нужно ограничить выборку правами — `NodeAccessFilter` в параметре `accessFilter`.
- Нужно отличить отсутствие прав от отсутствия совпадений — проверять права отдельным запросом.

## Параметры

- `action` — значение `StructureAction`, например `ViewAction`.
- `userId` — идентификатор пользователя или `null`.
- `allowedLevels` — ограничение уровней разрешения или `null`.
- `entityTypeFilter` — обязательный тип узлов в `NodeFilter`.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\SelectionCondition\Node\NodeAccessFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;
use Bitrix\HumanResources\Type\StructureAction;

// Идентификатор структуры компании
$structureId = 1;

$nodes = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        entityTypeFilter: NodeTypeFilter::createForDepartment(),
        structureId: $structureId,
        accessFilter: new NodeAccessFilter(
            action: StructureAction::ViewAction,
        ),
    ))
    ->getAll();
```

## Антипаттерны

### ❌ Фильтр доступа без `entityTypeFilter`
```php
// ПЛОХО: тип узла не задан
$filter = new NodeFilter(
    structureId: 1,
    accessFilter: new NodeAccessFilter(action: StructureAction::ViewAction),
);
```
**Почему плохо:** при подготовке фильтра возникает `Bitrix\Main\ArgumentException`.
**Как надо:** всегда задавать `entityTypeFilter`, например `NodeTypeFilter::createForDepartment()`.

### ❌ Вывод «нет прав» по пустой коллекции
**Почему плохо:** пустая коллекция означает и отсутствие прав, и отсутствие совпадений по другим условиям.
**Как надо:** проверять права отдельным запросом или сервисом и не смешивать два состояния.

### ❌ Проверка доступа только в интерфейсе
**Почему плохо:** скрытая кнопка не защищает данные; выборка должна ограничиваться на сервере.
**Как надо:** передавать `NodeAccessFilter` в серверном запросе.

## Чек-лист

- [ ] В `NodeFilter` задан `entityTypeFilter`?
- [ ] В `NodeAccessFilter` передан `action`?
- [ ] `userId: null` используется осознанно для текущего пользователя?
- [ ] Пустая коллекция не трактуется как отказ в доступе?
- [ ] Доступ проверяется на сервере, а не только скрытием кнопки?

## Связанные разделы

- @docs/modules/humanresources/builders/node-filter.md — параметры фильтра узлов.
- @docs/modules/humanresources/performance/diagnostics.md — диагностика пустых результатов.
