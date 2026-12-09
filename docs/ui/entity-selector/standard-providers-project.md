---
title: "Провайдер project"
description: "Провайдер project: отбор групп и проектов по projectId, type, extranet, features; футер создания и провайдер project-access-codes."
ai_summary: "ProjectProvider возвращает группы и проекты, в которых участвует текущий пользователь, и добавляет вкладку «Группы». Параметры projectId, !projectId, type, project, extranet и features ограничивают выборку. Футер создания управляют createProjectLink, checkFeatureForCreate и lockProjectLink. Для кодов доступа используют project-access-codes."
tags: [bitrix, ui, entity-selector, providers, project, socialnetwork]
---

# Провайдер project

## Описание

Провайдер `Bitrix\Socialnetwork\Integration\UI\EntitySelector\ProjectProvider` возвращает группы и проекты, в которых участвует текущий пользователь. Модуль: `socialnetwork`. `entityId`: `project`.

Провайдер автоматически добавляет вкладку «Группы» и, если пользователь может создать проект, футер со ссылкой создания.

## Границы

- Покрывает: `ProjectProvider` — `entityId` `project`, фильтры `projectId`, `type`, `project`, `extranet`, `features`, футер создания и `project-access-codes`.
- Не покрывает: составные элементы `meta-user` и футер диалога целиком.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/dialog-footer.md`: футер диалога.

## Как выбрать

- Если нужны только группы-проекты — используйте `project: true`.
- Если нужен конкретный тип проекта — ограничивайте параметром `type`.

## Параметры

**Отбор проектов**

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `projectId` | `int` или `int[]` | Ограничивает выбор списком разрешенных проектов |
| `!projectId` | `int` или `int[]` | Исключает проекты по списку идентификаторов |
| `type` | `string[]` | Ограничивает выбор типами проектов |
| `!type` | `string[]` | Исключает типы проектов |
| `project` | `boolean` | Показывает только группы, отмеченные как проект |
| `extranet` | `boolean` | Только внешние (`true`) или только внутренние (`false`) проекты |
| `landing` | `boolean` | Только проекты, отмеченные для публикации на витрине |
| `features` | `Object` | Ограничивает проектами с указанными правами, например `{ tasks: ['view'] }` |
| `checkCollabInviteOption` | `boolean` | Учитывает настройку «кто может приглашать» для collab. По умолчанию `false` |

**Загрузка и футер**

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `fillRecentTab` | `boolean` | Заполнять вкладку «Последние» проектами |
| `maxProjectsInRecentTab` | `number` | Максимум во вкладке «Последние». По умолчанию `30` |
| `searchLimit` | `number` | Максимум в результатах поиска. По умолчанию `100` |
| `createProjectLink` | `boolean` | Показывает ссылку создания проекта в футере |
| `checkFeatureForCreate` | `boolean` | Скрывает ссылку создания, если функциональность групп отключена |
| `lockProjectLink` | `boolean` | Блокирует ссылку создания. По умолчанию `false` |
| `lockProjectLinkFeatureId` | `string` | Идентификатор тарифного ограничения ссылки создания |
| `shouldSelectProjectDates` | `boolean` | Добавляет в `customData` даты начала и окончания |
| `shouldSelectDialogId` | `boolean` | Добавляет в `customData` идентификатор чата проекта |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'project',
            options: {
                extranet: false,
                type: ['group'],
            },
        },
    ],
});
```

Выбор кодов доступа проекта:

```js
const dialog = new Dialog({
    targetNode: button,
    context: 'MY_MODULE_PROJECT_ACCESS',
    entities: [
        {
            id: 'project-access-codes',
            dynamicLoad: true,
            dynamicSearch: true,
        },
    ],
});
```

## Антипаттерны

### ❌ `type` со значением, которого нет в установке
```js
// ПЛОХО: тип projects может быть не зарегистрирован
options: { type: ['projects'] }
```
**Почему плохо:** полный набор значений зависит от типов проектов модуля `socialnetwork`. Неподтвержденное значение исключит все элементы.
**Как надо:** передавать `type` только для типов, которые есть в текущей установке.

### ❌ Одновременные `project: true` и `!type`

```js
options: { project: true, '!type': ['group'] }
```
**Почему плохо:** фильтры сужают выборку с разных сторон, и в результате не остается ни одного проекта.
**Как надо:** проверять комбинацию фильтров на реальных данных.

### ❌ Расчет на футер создания без прав

```js
options: { createProjectLink: true }
```
**Почему плохо:** ссылка создания появляется только при наличии прав и включенной функциональности.
**Как надо:** не строить сценарий вокруг футера, а проверять права через `features`.

## Чек-лист

- [ ] `type` содержит только типы, зарегистрированные в установке?
- [ ] Комбинация `project: true` и `!type` проверена на реальных данных?
- [ ] Сценарий не строится на футере создания без проверки прав?
- [ ] Для кодов доступа используется `project-access-codes`, а не `project`?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-meta-user.md — составные элементы.
- @docs/ui/entity-selector/dialog-footer.md — футер диалога.
