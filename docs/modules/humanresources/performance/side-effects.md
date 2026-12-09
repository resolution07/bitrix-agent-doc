---
title: "Побочные эффекты изменений и устаревший API"
description: "Режим replaceExisting, каскад настроек, интерпретация права увольнения и замена устаревших методов поиска ролей."
ai_summary: "replaceExisting затрагивает связи во всех структурах. Настройки управляемых подразделений распространяются на дочерние узлы. Устаревшие findByUserIdAndStructureRoles и setStructureRoles заменяют roleXmlIds и roleFilter."
tags: [bitrix, humanresources, side-effects, deprecated, roles, settings]
---

# Побочные эффекты изменений и устаревший API

## Описание

Некоторые ошибки проявляются после успешного вызова метода. Перед изменением запишите исходное состояние и проверьте возвращаемое значение или повторное чтение.

Режим `replaceExisting: true` метода `assignToDepartments()` затрагивает связи пользователя во всех структурах. Передавайте полный набор подразделений, который нужно сохранить, и повторно читайте связи после изменения.

Методы изменения настроек управляемых подразделений распространяют значение на дочерние узлы. Сравнивайте возвращенные идентификаторы с ожидаемой областью изменения. Повторная запись `AiReports = true` вызывает событие `OnAiReportsEnabled`.

`getUserIdsWithFirePermission()` возвращает активных пользователей, которым право выдано через роль, и не включает администратора, если право доступно только из-за административного статуса. Используйте результат для анализа ролевых назначений, а не как полный список эффективного доступа.

В новом коде используйте актуальный API поиска ролей. В `Node\UserService` методы `findByUserIdAndStructureRoles()` и `findAllByUserIdAndStructureRoles()` заменены на `findByUserIdAndRoleXmlIds()` и `findAllByUserIdAndRoleXmlIds()`. В `NodeMemberDataBuilder` вместо `setStructureRoles()` и `addStructureRole()` передавайте `roleFilter`.

## Границы

- Покрывает: `replaceExisting`, каскад настроек на дочерние узлы, `getUserIdsWithFirePermission()` и устаревшие методы ролей.
- Не покрывает: чтение boolean-настроек и изменение настроек управляемых подразделений.
- Смежное — `@docs/modules/humanresources/settings/update-settings.md`: каскад настроек; `@docs/modules/humanresources/users/assign-departments.md`: назначение в подразделения.

## Как выбрать

- Нужно заменить все связи пользователя — `replaceExisting: true` с полным набором подразделений.
- Нужно дополнить связи — режим замены не использовать.

## Параметры

- `replaceExisting` — `true` заменяет все связи пользователя с подразделениями.
- `$affectedNodeIds` — идентификаторы измененных узлов и потомков.
- `roleXmlIds` — внешние идентификаторы стандартных ролей.
- `roleFilter` — объект `RoleFilter` в фильтре участников.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\EntityIdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\RoleFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeMemberFilter;
use Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder;
use Bitrix\HumanResources\Type\NodeMemberRole;

$filter = new NodeMemberFilter(
    entityIdFilter: EntityIdFilter::fromEntityId(123),
    nodeFilter: new NodeFilter(
        entityTypeFilter: NodeTypeFilter::createForDepartment(),
        structureId: 1,
    ),
    roleFilter: RoleFilter::fromRole(NodeMemberRole::Head),
);

$members = NodeMemberDataBuilder::createWithFilter($filter)->getAll();
```

## Антипаттерны

### ❌ `replaceExisting: true` без полного набора связей
```php
// ПЛОХО: остальные подразделения будут удалены во всех структурах
$departmentUserService->assignToDepartments(
    userId: 25,
    departmentIds: [15],
    replaceExisting: true,
    structureId: 2,
);
```
**Почему плохо:** режим замены не ограничен `structureId` и удаляет все подразделения, которых нет в массиве.
**Как надо:** передавать полный набор связей и проверять результат чтением.

### ❌ Устаревшие методы поиска ролей
```php
// ПЛОХО: устаревший API
$userService->findAllByUserIdAndStructureRoles($userId, $roles);
```
**Почему плохо:** методы `findByUserIdAndStructureRoles()` и `findAllByUserIdAndStructureRoles()` устарели.
**Как надо:** использовать `findByUserIdAndRoleXmlIds()` и `findAllByUserIdAndRoleXmlIds()`.

### ❌ `setStructureRoles()` вместе с `roleFilter`
```php
// ПЛОХО: сочетание приводит к InvalidArgumentException
$builder->setStructureRoles($roles)->setFilter($filterWithRoleFilter);
```
**Почему плохо:** устаревший метод нельзя сочетать с актуальным `roleFilter`.
**Как надо:** передавать роли только через `roleFilter`.

### ❌ Трактовка списка увольнения как полного доступа
**Почему плохо:** администраторы с правом по статусу не попадают в результат.
**Как надо:** использовать метод для анализа ролей, а эффективные права проверять отдельно.

## Исключения и legacy

- `findByUserIdAndStructureRoles()` и `findAllByUserIdAndStructureRoles()` устарели: используйте `findByUserIdAndRoleXmlIds()` и `findAllByUserIdAndRoleXmlIds()`.
- `setStructureRoles()` и `addStructureRole()` в `NodeMemberDataBuilder` заменены на `roleFilter`; сочетание с `roleFilter` дает `InvalidArgumentException`.

## Чек-лист

- [ ] При `replaceExisting: true` передан полный набор подразделений?
- [ ] Связи перечитаны после изменения?
- [ ] Возвращенные идентификаторы сверены с ожидаемой областью каскада?
- [ ] Для поиска ролей используются методы с `roleXmlIds`?
- [ ] `setStructureRoles()` не сочетается с `roleFilter`?
- [ ] Список увольнения не трактуется как полный эффективный доступ?

## Связанные разделы

- @docs/modules/humanresources/users/assign-departments.md — назначение в подразделения.
- @docs/modules/humanresources/settings/update-settings.md — каскад настроек.
