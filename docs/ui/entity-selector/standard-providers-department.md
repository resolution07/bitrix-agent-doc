---
title: "Провайдер department"
description: "Провайдер department: дерево отделов, selectMode usersOnly, departmentsOnly, usersAndDepartments, глубина, счетчики и userOptions."
ai_summary: "DepartmentProvider строит дерево структуры компании и добавляет вкладку «Отделы». selectMode определяет, что можно выбрать: сотрудников, отделы целиком или оба варианта. allowFlatDepartments добавляет вариант без вложенных подразделений, allowOnlyUserDepartments ограничивает дерево отделами пользователя, userOptions передает настройки внутреннему UserProvider."
tags: [bitrix, ui, entity-selector, providers, department, intranet]
---

# Провайдер department

## Описание

Провайдер `Bitrix\Intranet\Integration\UI\EntitySelector\DepartmentProvider` строит дерево структуры компании. Модули: `intranet`, `socialnetwork`, `iblock`. `entityId`: `department`.

Провайдер автоматически добавляет вкладку «Отделы» с деревом подразделений. Режим `selectMode` определяет, что можно выбрать: сотрудников, отделы целиком или оба варианта.

## Границы

- Покрывает: `DepartmentProvider` — `selectMode`, `allowFlatDepartments`, `allowOnlyUserDepartments`, `depthLevel`, `userOptions` и вкладку «Отделы».
- Не покрывает: провайдер `user`, составные элементы `meta-user` и общий список провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers-user.md`: параметры `userOptions`.

## Как выбрать

- Если можно выбрать только сотрудников — `selectMode: 'usersOnly'`.
- Если можно выбрать только отделы — `selectMode: 'departmentsOnly'`.
- Если нужны и сотрудники, и отделы — `selectMode: 'usersAndDepartments'`.

## Параметры

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `selectMode` | `'usersOnly'`, `'departmentsOnly'` или `'usersAndDepartments'` | Что можно выбрать в диалоге. По умолчанию `usersOnly` |
| `allowFlatDepartments` | `boolean` | Добавляет для `usersAndDepartments` вариант «сотрудники отдела без вложенных подразделений». По умолчанию `false` |
| `allowOnlyUserDepartments` | `boolean` | Ограничивает дерево отделами текущего пользователя. По умолчанию `false` |
| `allowSelectRootDepartment` | `boolean` | Разрешает выбрать корневой отдел. По умолчанию `true` для `departmentsOnly`, иначе `false` |
| `hideChatBotDepartment` | `boolean` | Скрывает служебный отдел чат-бота. По умолчанию `true` |
| `fillDepartmentsTab` | `boolean` | Заполнять вкладку «Отделы» при открытии. По умолчанию `true` |
| `fillRecentTab` | `boolean` | Заполнять вкладку «Последние» отделами. Только с `departmentsOnly`. По умолчанию `false` |
| `depthLevel` | `number` | Глубина дерева для вкладки «Последние». По умолчанию `1` |
| `shouldCountSubdepartments` | `boolean` | Добавляет в `customData` количество вложенных подразделений |
| `shouldCountUsers` | `boolean` | Добавляет в `customData` количество сотрудников отдела |
| `userOptions` | `Object` | Параметры внутреннего `UserProvider`; принимает те же ключи, что и провайдер `user` |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'department',
            options: {
                selectMode: 'usersAndDepartments',
                allowFlatDepartments: true,
            },
        },
    ],
});
```

## Антипаттерны

### ❌ `fillRecentTab: true` при `selectMode: 'usersOnly'`
```js
// ПЛОХО: параметр работает только для departmentsOnly
options: {
    selectMode: 'usersOnly',
    fillRecentTab: true,
}
```
**Почему плохо:** вкладка «Последние» не будет заполняться отделами, потому что режим выбора другой.
**Как надо:** использовать `fillRecentTab` вместе с `selectMode: 'departmentsOnly'`.

### ❌ `usersAndDepartments` без `allowFlatDepartments`

```js
options: { selectMode: 'usersAndDepartments' }
```
**Почему плохо:** пользователь не сможет выбрать сотрудников отдела без вложенных подразделений, хотя сценарий этого ожидает.
**Как надо:** включать `allowFlatDepartments: true`, если нужен такой вариант.

### ❌ Ожидание корневого отдела в `usersOnly`

```js
options: { selectMode: 'usersOnly' }
```
**Почему плохо:** `allowSelectRootDepartment` по умолчанию `true` только для `departmentsOnly`; в других режимах компанию целиком выбрать нельзя.
**Как надо:** явно включать параметр, если корневой отдел должен быть доступен.

## Чек-лист

- [ ] `selectMode` соответствует тому, что должен выбрать пользователь?
- [ ] `fillRecentTab` включен только вместе с `selectMode: 'departmentsOnly'`?
- [ ] `allowFlatDepartments` включен, если нужен выбор сотрудников отдела без подразделений?
- [ ] Модули `intranet`, `socialnetwork` и `iblock` установлены?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-user.md — параметры `userOptions`.
- @docs/ui/entity-selector/dialog-itemnode-class.md — работа с деревом.
