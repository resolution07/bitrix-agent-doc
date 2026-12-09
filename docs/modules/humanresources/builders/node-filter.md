---
title: "Фильтр узлов NodeFilter"
description: "Параметры NodeFilter: идентификаторы, тип, структура, направление и глубина, активность, доступ и поиск по названию."
ai_summary: "NodeFilter объединяет условия узлов через AND. Тип задают NodeTypeFilter, активность — boolean или NodeActiveFilter, название — строкой или NodeNameFilter. setFilter и addFilter принимают только NodeFilter."
tags: [bitrix, humanresources, builders, nodefilter, activity]
---

# Фильтр узлов NodeFilter

## Описание

Объект `NodeFilter` описывает признаки, которым должны одновременно соответствовать узлы: идентификатор, тип, положение в иерархии, активность, название и доступность пользователю. Создайте фильтр с нужными условиями и передайте его в `NodeDataBuilder`.

Методы `setFilter()` и `addFilter()` класса `NodeDataBuilder` принимают только объекты `NodeFilter`; объект другого типа приводит к `InvalidArgumentException`.

Конструктор принимает именованные параметры:

- `idFilter` — ограничивает выборку идентификаторами узлов;
- `entityTypeFilter` — выбирает подразделения, команды или оба типа;
- `structureId` — задает идентификатор структуры;
- `direction` и `depthLevel` — направление и глубина обхода;
- `active` — фильтр активности;
- `accessFilter` — права пользователя;
- `name` — поиск по названию.

Для подразделений используйте `NodeTypeFilter::createForDepartment()`, для команд — `createForTeam()`. Если выборка должна содержать оба типа, создайте фильтр методом `NodeTypeFilter::fromNodeTypes()` и передайте массив значений `NodeEntityType`.

Если `structureId` равен `null`, конструктор пытается получить структуру по умолчанию. Передавайте известный идентификатор явно, чтобы запрос не зависел от конфигурации.

## Границы

- Покрывает: параметры `NodeFilter` — `idFilter`, `entityTypeFilter`, `structureId`, `direction`, `depthLevel`, `active`, `accessFilter`, `name`.
- Не покрывает: фильтр доступа `NodeAccessFilter` и общие методы билдера.
- Смежное — `@docs/modules/humanresources/builders/access-filter.md`: фильтр доступа; `@docs/modules/humanresources/builders/overview.md`: методы настройки.

## Как выбрать

- Нужны подразделения — `NodeTypeFilter::createForDepartment()`.
- Нужны команды — `NodeTypeFilter::createForTeam()`.
- Нужны оба типа — `fromNodeTypes()` с массивом `NodeEntityType`.
- Условие активности не нужно — `NodeActiveFilter::ALL`.

## Параметры

Активность в `NodeFilter`:

| Значение | Условие |
|---|---|
| `true` | `GLOBAL_ACTIVE = true` |
| `false` | `GLOBAL_ACTIVE = false` |
| `NodeActiveFilter::ALL` | Условие активности не добавляется |
| `NodeActiveFilter::ONLY_ACTIVE` | `GLOBAL_ACTIVE = true` |
| `NodeActiveFilter::ONLY_GLOBAL_ACTIVE` | `ACTIVE = true` |

Поле `ACTIVE` описывает состояние самого узла, `GLOBAL_ACTIVE` учитывает состояние его ветки. Выбирайте значение по создаваемому условию, а не только по названию элемента перечисления.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;

// Идентификатор структуры компании
$structureId = 1;

$filter = new NodeFilter(
    entityTypeFilter: NodeTypeFilter::createForTeam(),
    structureId: $structureId,
    active: true,
);

$teams = NodeDataBuilder::createWithFilter($filter)->getAll();
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;

// Идентификатор узла
$nodeId = 42;

$node = NodeDataBuilder::createWithFilter(
    NodeFilter::createWithNodeId($nodeId),
)->get();

if ($node === null)
{
    throw new \RuntimeException('Узел не найден');
}
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeNameFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;

// Идентификатор структуры компании
$structureId = 1;

$teams = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        entityTypeFilter: NodeTypeFilter::createForTeam(),
        name: new NodeNameFilter(
            name: 'Разработка',
            strict: false,
        ),
        structureId: $structureId,
    ))
    ->setLimit(50)
    ->getAll();
```

## Антипаттерны

### ❌ Передача в `setFilter()` объекта другого типа
```php
// ПЛОХО: NodeMemberFilter не подходит для NodeDataBuilder
$builder->setFilter(new NodeMemberFilter());
```
**Почему плохо:** методы `NodeDataBuilder` принимают только `NodeFilter` и выбрасывают `InvalidArgumentException`.
**Как надо:** использовать `NodeFilter` для узлов и `NodeMemberFilter` для связей.

### ❌ Трактовка `NodeActiveFilter::ONLY_ACTIVE` как «только активные»
**Почему плохо:** в `NodeFilter` это значение соответствует условию `GLOBAL_ACTIVE = true`, а `ONLY_GLOBAL_ACTIVE` — `ACTIVE = true`; названия не совпадают с интуитивным смыслом.
**Как надо:** сверяться с таблицей условий и проверять итоговую коллекцию.

### ❌ Опора на структуру по умолчанию
**Почему плохо:** результат зависит от текущей конфигурации и может измениться на другой установке.
**Как надо:** передавать `structureId` явно.

## Чек-лист

- [ ] В `setFilter()` и `addFilter()` передан объект `NodeFilter`?
- [ ] `structureId` задан явно, а не взят по умолчанию?
- [ ] Тип узла соответствует задаче: подразделение или команда?
- [ ] Значение активности сверено с таблицей условий `ACTIVE` и `GLOBAL_ACTIVE`?
- [ ] Для фильтра доступа задан `entityTypeFilter`?

## Связанные разделы

- @docs/modules/humanresources/builders/overview.md — общие методы билдеров.
- @docs/modules/humanresources/builders/access-filter.md — фильтр доступа.
