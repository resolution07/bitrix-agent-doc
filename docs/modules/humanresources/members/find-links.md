---
title: "Поиск связей пользователей с узлами"
description: "Метод findAllByEntityIds: поиск подразделений и команд пользователей, ограничение узлами и структурой, фильтр активности."
ai_summary: "findAllByEntityIds возвращает NodeMemberCollection по идентификаторам пользователей. Параметры nodeIds, structureId, structureAction и nodeActiveFilter сужают выборку. Один пользователь может встречаться несколько раз — по числу ролей."
tags: [bitrix, humanresources, members, entities, filters]
---

# Поиск связей пользователей с узлами

## Описание

`findAllByEntityIds()` определяет, в каких подразделениях или командах состоят известные пользователи. Идентификаторы передают в `entityIds`, нужные типы узлов — в `nodeTypes`. По умолчанию метод ищет пользователей только в активных подразделениях.

Метод возвращает коллекцию `Bitrix\HumanResources\Item\Collection\NodeMemberCollection`. Элемент коллекции — объект `NodeMember`; пустая коллекция означает отсутствие подходящих связей. Один пользователь может встретиться несколько раз, если состоит в нескольких узлах или имеет несколько ролей в одном узле: каждой роли соответствует отдельный элемент.

Чтобы найти связи только в известных узлах, передайте их идентификаторы в `nodeIds`. Параметр `structureId` ограничивает поиск одной структурой, `structureAction` — узлами, для которых текущему пользователю доступно указанное действие. Для `nodeActiveFilter` по умолчанию используется `NodeActiveFilter::ONLY_GLOBAL_ACTIVE`.

Пустой результат — корректный ответ поиска. Проверяйте количество элементов перед обработкой и отдельно проверяйте `null` для одиночных методов.

## Границы

- Покрывает: `findAllByEntityIds()` — поиск узлов пользователей, параметры `nodeIds`, `structureId`, `structureAction`, `nodeActiveFilter`.
- Не покрывает: поиск участников по роли и связи в запросах `UserTable`.
- Смежное — `@docs/modules/humanresources/members/roles.md`: участники по роли; `@docs/modules/humanresources/members/user-queries.md`: связи в запросах пользователей.

## Как выбрать

- Нужны подразделения — достаточно значения по умолчанию.
- Нужны команды — передать `nodeTypes` с `NodeEntityType::TEAM`.
- Нужны связи в известных узлах — передать `nodeIds`.
- Нужны только доступные узлы — передать `structureAction`.

## Параметры

- `entityIds` — идентификаторы пользователей.
- `nodeIds` — узлы, в которых нужно искать связи.
- `nodeTypes` — типы узлов; для команд добавьте `TEAM`.
- `structureId` — идентификатор структуры.
- `structureAction` — проверяемое действие.
- `nodeActiveFilter` — фильтр активности узлов.

## Пример

```php
use Bitrix\HumanResources\Type\NodeEntityType;

$userIds = [25, 31, 42];

// Сервис участников получен в первом примере
$members = $memberService->findAllByEntityIds(
    entityIds: $userIds, // ID пользователей, связи которых нужно найти
    nodeTypes: [
        NodeEntityType::DEPARTMENT, // подразделения
        NodeEntityType::TEAM, // команды
    ],
);

foreach ($members as $member)
{
    echo "Пользователь {$member->entityId}, узел {$member->nodeId}\n";
}
```

Ошибки и исключения:

| Исключение | На каком этапе возможно |
|---|---|
| `Bitrix\Main\ArgumentException` | Подготовка поискового запроса и его аргументов |
| `Bitrix\Main\ObjectPropertyException` | Подготовка и чтение данных ORM |
| `Bitrix\Main\SystemException` | Подготовка или выполнение операции сервиса |
| `Bitrix\HumanResources\Exception\WrongStructureItemException` | Обработка элемента структуры компании |
| `Bitrix\Main\DB\SqlQueryException` | Выполнение ORM-запроса через `exec()` |

## Антипаттерны

### ❌ Подсчет уникальных пользователей по размеру коллекции
```php
// ПЛОХО: один пользователь может встречаться несколько раз
$userCount = $members->count();
```
**Почему плохо:** каждой роли и каждому узлу соответствует отдельный элемент, поэтому размер коллекции не равен числу пользователей.
**Как надо:** собирать уникальные `entityId` или использовать `getUniqueEntityIds()`, если метод доступен.

### ❌ Ожидание команд без `nodeTypes`
**Почему плохо:** по умолчанию метод ищет только активные подразделения, и команды молча исключаются.
**Как надо:** явно передавать `nodeTypes` с `NodeEntityType::TEAM`.

## Чек-лист

- [ ] В `nodeTypes` добавлен `TEAM`, если нужны команды?
- [ ] `structureId` задан, если поиск ограничен одной структурой?
- [ ] Уникальные пользователи считаются по `entityId`, а не по размеру коллекции?
- [ ] Пустая коллекция обрабатывается как корректный результат?
- [ ] `nodeActiveFilter` выбран осознанно, а не оставлен по умолчанию?

## Связанные разделы

- @docs/modules/humanresources/members/roles.md — поиск участников по роли.
- @docs/modules/humanresources/members/user-queries.md — связи в запросах пользователей.
