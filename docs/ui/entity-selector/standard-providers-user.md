---
title: "Провайдер user"
description: "Провайдер user: отбор пользователей по userId, activeUsers, intranetUsersOnly, emailUsers, nameTemplate, футер приглашений и лимиты загрузки."
ai_summary: "UserProvider ищет и возвращает пользователей установки. Параметры options отбирают по userId, !userId, activeUsers, intranetUsersOnly, extranetUsersOnly, emailUsers и networkUsers, настраивают nameTemplate и selectFields. Футер приглашений управляется inviteEmployeeLink, inviteExtranetLink, inviteGuestLink и lockGuestLink, загрузка — fillDialog, maxUsersInRecentTab и searchLimit."
tags: [bitrix, ui, entity-selector, providers, user, socialnetwork]
---

# Провайдер user

## Описание

Провайдер `Bitrix\Socialnetwork\Integration\UI\EntitySelector\UserProvider` ищет и возвращает пользователей текущей установки. Модуль: `socialnetwork`. `entityId`: `user`.

Провайдер автоматически заполняет вкладку «Последние» первыми пользователями текущей установки и историей выбора текущего контекста. Если установлен модуль `intranet`, провайдер может добавить в футер диалога ссылку приглашения сотрудника или внешнего пользователя.

## Границы

- Покрывает: `UserProvider` — `entityId` `user`, отбор по `userId`, `activeUsers`, `intranetUsersOnly`, `emailUsers`, `nameTemplate`, футер приглашений и лимиты.
- Не покрывает: отделы `department`, составные элементы `meta-user` и историю недавних.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers-department.md`: отделы и сотрудники.

## Как выбрать

- Если нужны только сотрудники компании — `intranetUsersOnly: true`.
- Если нужны только внешние пользователи — `extranetUsersOnly: true`.
- Если нужны почтовые пользователи — `emailUsers` или `emailUsersOnly`.

## Параметры

**Отбор пользователей**

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `userId` | `int` или `int[]` | Ограничивает выбор списком разрешенных идентификаторов |
| `!userId` | `int` или `int[]` | Исключает пользователей по списку идентификаторов |
| `activeUsers` | `boolean` | Только активные (`true`) или только уволенные (`false`) |
| `intranetUsersOnly` | `boolean` | Только сотрудники компании |
| `extranetUsersOnly` | `boolean` | Только внешние пользователи |
| `onlyWithEmail` | `boolean` | Только пользователи с заполненным email |
| `emailUsers` | `boolean` | Включает почтовых пользователей. По умолчанию `false` |
| `emailUsersOnly` | `boolean` | Только почтовые пользователи |
| `myEmailUsers` | `boolean` | Почтовые пользователи, приглашенные текущим пользователем. По умолчанию `true` |
| `networkUsers` | `boolean` | Включает пользователей Битрикс24.Network. По умолчанию `false` |
| `networkUsersOnly` | `boolean` | Только пользователи Битрикс24.Network |
| `collabers` | `boolean` | Включает коллаберов. По умолчанию `true` |

**Оформление и футер**

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `nameTemplate` | `string` | Шаблон формата имени. По умолчанию формат имени сайта |
| `selectFields` | `string[]` | Дополнительные поля профиля в `customData`, например `workPosition`, `email`, `phone` |
| `showInvitationFooter` | `boolean` | Показывает ссылку приглашения в футере. По умолчанию `true` |
| `inviteEmployeeLink` | `boolean` | Ссылка приглашения сотрудника. По умолчанию `true` |
| `inviteExtranetLink` | `boolean` | Ссылка приглашения внешнего пользователя. По умолчанию `false` |
| `inviteGuestLink` | `boolean` | Ссылка приглашения гостя. По умолчанию `false` |
| `footerInviteIntranetOnly` | `boolean` | Ограничивает приглашение сотрудниками компании |
| `lockGuestLink` | `boolean` | Блокирует ссылку приглашения гостя. По умолчанию `false` |
| `lockGuestLinkFeatureId` | `string` | Идентификатор тарифного ограничения гостевой ссылки |

**Загрузка**

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `fillDialog` | `boolean` | Автоматически заполнять диалог и вкладку «Последние». По умолчанию `true` |
| `maxUsersInRecentTab` | `number` | Максимум во вкладке «Последние». По умолчанию `50` |
| `searchLimit` | `number` | Максимум в результатах поиска. По умолчанию `100` |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'user',
            options: {
                intranetUsersOnly: true,
                inviteEmployeeLink: false,
            },
        },
    ],
});
```

## Антипаттерны

### ❌ Ожидание внешних пользователей без флага
```js
// ПЛОХО: intranetUsersOnly отсекает экстранет
options: { intranetUsersOnly: true }
```
**Почему плохо:** флаг ограничивает выбор сотрудниками компании, и внешние пользователи не появятся.
**Как надо:** убирать `intranetUsersOnly` или использовать `extranetUsersOnly`.

### ❌ `userId` со строками вместо чисел

```js
options: { userId: ['1', '2'] }
```
**Почему плохо:** параметр ожидает `int` или `int[]`; строковые значения могут не совпасть при фильтрации.
**Как надо:** приводить идентификаторы к числам.

## Чек-лист

- [ ] Фильтры не отсекают нужных пользователей, например экстранет без явного флага?
- [ ] `userId` и `!userId` передаются числами?
- [ ] `selectFields` содержит только нужные дополнительные поля профиля?
- [ ] Ссылки приглашений включены осознанно и с проверкой прав?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-department.md — отделы и сотрудники.
- @docs/ui/entity-selector/dialog-recent-items.md — история недавних.
