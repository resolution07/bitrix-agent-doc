---
title: "Сервис участников NodeMemberService"
description: "Назначение NodeMemberService, свойства объекта NodeMember, отложенная загрузка узла и выбор между сервисом и билдером участников."
ai_summary: "NodeMember связывает пользователя с узлом и хранит роли. Свойство node загружается отложенно, nodeId доступен сразу. Сервис подходит для типового поиска, билдер — для составных фильтров."
tags: [bitrix, humanresources, members, nodemember, services]
---

# Сервис участников NodeMemberService

## Описание

Объект `Bitrix\HumanResources\Item\NodeMember` связывает пользователя с подразделением или командой. Для каждого узла объект хранит отдельный набор ролей пользователя. Один пользователь может встретиться в коллекции несколько раз, если состоит в нескольких узлах или имеет несколько ролей в одном узле.

Сервис `Bitrix\HumanResources\Public\Service\NodeMemberService` находит связи пользователей с узлами и участников с заданной ролью. Методы сервиса:

| Задача | Метод | Результат |
|---|---|---|
| Найти подразделения или команды известных пользователей | `findAllByEntityIds()` | Коллекция связей |
| Получить участников узла с заданным числовым идентификатором роли | `findAllByRoleIdAndNodeId()` | Коллекция участников |
| Найти узлы пользователя по стандартным ролям | `findByUserIdAndRoleXmlIds()` или `findAllByUserIdAndRoleXmlIds()` | Связь, `null` или коллекция |
| Получить подразделения, которыми управляет пользователь | `getManagedDepartmentNodes()` | Коллекция связей |
| Добавить сведения об узлах в запрос пользователей | `injectUserNodeSubquery()` | Дополненный ORM-запрос |
| Отсортировать пользователей по узлам и ролям | `injectUserNodeSort()` | ORM-запрос с сортировкой |

Сервис выбирают для типового поиска связей и расширения запросов `Bitrix\Main\UserTable`. Билдер `NodeMemberDataBuilder` используют, когда один запрос объединяет несколько фильтров по узлам, пользователям, ролям, иерархии или доступу. Методы поиска только читают связи; `injectUserNodeSubquery()` и `injectUserNodeSort()` меняют настройки переданного объекта `Query`, а данные загружаются после `exec()`.

## Границы

- Покрывает: `NodeMemberService`, свойства `NodeMember`, отложенную загрузку `node` и выбор между сервисом и билдером.
- Не покрывает: поиск участников по роли и составной фильтр связей.
- Смежное — `@docs/modules/humanresources/members/roles.md`: роли и участники узла; `@docs/modules/humanresources/builders/member-filter.md`: составной фильтр.

## Как выбрать

- Нужен типовой поиск связей или расширение запроса `UserTable` — сервис.
- Нужно объединить фильтры по узлам, ролям, иерархии и доступу — билдер.
- Нужен только идентификатор узла — `nodeId`, без загрузки `node`.

## Параметры

Свойства `NodeMember`:

| Свойство | Тип | Назначение |
|---|---|---|
| `id` | `?int` | Идентификатор связи |
| `entityType` | `MemberEntityType` | Тип объекта участника |
| `entityId` | `int` | Идентификатор объекта, для пользователя — его ID |
| `nodeId` | `int` | Идентификатор узла |
| `active` | `?bool` | Признак активности участника |
| `roles` | `?array<int>` | Идентификаторы ролей в результатах чтения |
| `role` | `?int` | Идентификатор роли для создания или изменения связи |
| `icon` | `?string` | Строковое значение значка |
| `addedBy` | `?int` | Кто добавил участника |
| `createdAt`, `updatedAt` | `?DateTime` | Даты создания и изменения |
| `node` | `?Node` | Объект связанного узла |

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\Main\Loader;

if (!Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Требуется модуль humanresources');
}

$memberService = Container::getNodeMemberService();
```

```php
$userId = 25;
$structureId = 1;

// Сервис участников получен в первом примере
$members = $memberService->findAllByEntityIds(
    entityIds: [$userId], // ID пользователя
    nodeIds: [10, 20, 30], // узлы, в которых нужно искать связь
    nodeTypes: [NodeEntityType::DEPARTMENT], // только подразделения
    structureId: $structureId, // структура, которой принадлежат узлы
    structureAction: StructureAction::ViewAction, // доступные для просмотра узлы
    nodeActiveFilter: NodeActiveFilter::ONLY_GLOBAL_ACTIVE, // стандартный фильтр активности
);
```

## Антипаттерны

### ❌ Обращение к `$member->node` ради идентификатора
```php
// ПЛОХО: загружает связанный узел отдельным запросом
$nodeId = $member->node->id;
```
**Почему плохо:** свойство `node` использует отложенную загрузку, поэтому цикл по связям создает лишние запросы.
**Как надо:** использовать `$member->nodeId`, если достаточно идентификатора.

### ❌ Попытка изменить роли через `NodeMemberService`
**Почему плохо:** сервис не изменяет роли участников; такого контракта в публичном API нет.
**Как надо:** использовать только документированные операции и не обходить API внутренними классами.

## Чек-лист

- [ ] Для идентификатора узла используется `nodeId`, а не `node`?
- [ ] `Loader::includeModule('humanresources')` проверен до обращения к `Container`?
- [ ] Сервис не используется для изменения ролей?
- [ ] Билдер выбран только там, где нужен составной фильтр?
- [ ] Результат проверен как коллекция или `null` по контракту метода?

## Связанные разделы

- @docs/modules/humanresources/members/find-links.md — поиск связей пользователей.
- @docs/modules/humanresources/members/roles.md — роли и участники узла.
- @docs/modules/humanresources/builders/member-filter.md — составной фильтр участников.
