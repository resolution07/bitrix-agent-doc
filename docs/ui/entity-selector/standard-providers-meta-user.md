---
title: "Провайдер meta-user"
description: "Провайдер meta-user: составные элементы all-users и other-users, параметры allowView, title, deselectable, searchable, availableInRecentTab и sort."
ai_summary: "MetaUserProvider добавляет элементы, которые обозначают группу пользователей: all-users и other-users. Параметры вложенных полей задают allowView, title, deselectable, searchable, availableInRecentTab и sort. Сценарий сам разворачивает эти значения в список конкретных пользователей."
tags: [bitrix, ui, entity-selector, providers, meta-user, socialnetwork]
---

# Провайдер meta-user

## Описание

Провайдер `Bitrix\Socialnetwork\Integration\UI\EntitySelector\MetaUserProvider` добавляет в диалог составные элементы, которые обозначают группу пользователей, а не одного человека. Модуль: `socialnetwork`. `entityId`: `meta-user`.

Провайдер возвращает элементы `all-users` («Все сотрудники» или «Все пользователи») и `other-users` («Остальные сотрудники» или «Остальные пользователи»). Сценарий, который использует диалог, сам разворачивает эти значения в список конкретных пользователей.

## Границы

- Покрывает: `MetaUserProvider` — `entityId` `meta-user`, элементы `all-users` и `other-users`, параметры `allowView`, `title`, `deselectable`, `searchable`, `sort`.
- Не покрывает: провайдер `user`, отбор пользователей и обработку выбора в сценарии.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers-user.md`: провайдер `user`.

## Как выбрать

- Если нужен выбор всех сотрудников — используйте элемент `all-users`.
- Если нужны остальные, кроме выбранных, — используйте `other-users`.

## Параметры

Параметры `all-users` и `other-users` принимают одинаковый набор вложенных полей:

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `allowView` | `boolean` | Определяет, показывать ли элемент. По умолчанию виден всем, если модуль `intranet` не установлен, иначе только сотрудникам компании |
| `title` | `string` | Текст заголовка. По умолчанию локализованное «Все сотрудники» или «Остальные сотрудники» |
| `deselectable` | `boolean` | Разрешает снять выбор. По умолчанию `true` |
| `searchable` | `boolean` | Включает элемент в клиентский поиск. По умолчанию `false` |
| `availableInRecentTab` | `boolean` | Показывает элемент во вкладке «Последние». По умолчанию `true` |
| `sort` | `number` | Порядок среди недавних. По умолчанию порядковый номер элемента |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        { id: 'user' },
        {
            id: 'meta-user',
            options: {
                'all-users': { title: 'Все сотрудники компании' },
            },
        },
    ],
});
```

## Антипаттерны

### ❌ `meta-user` без разворачивания значения
```js
// ПЛОХО: в форму попадет значение all-users вместо списка людей
'Item:onSelect': (event) => {
    saveValue(event.getData().item.getId());
}
```
**Почему плохо:** `meta-user` — составной элемент, а не конкретный пользователь. Сохранив `all-users` как идентификатор, сценарий не сможет определить получателей.
**Как надо:** в обработчике выбора разворачивать `all-users` и `other-users` в список пользователей по правилам сценария.

### ❌ `searchable: true` для составного элемента

```js
options: { 'all-users': { searchable: true } }
```
**Почему плохо:** элемент начинает находиться по тексту и смешивается с обычными пользователями в результатах.
**Как надо:** оставлять `searchable` выключенным, если сценарий не требует поиска по группе.

### ❌ `allowView: true` без проверки модуля `intranet`

```js
options: { 'all-users': { allowView: true } }
```
**Почему плохо:** настройка по умолчанию зависит от установленного модуля; явное `true` показывает элемент всем, включая внешних пользователей.
**Как надо:** задавать `allowView` осознанно и проверять аудиторию сценария.

## Чек-лист

- [ ] Значение `all-users` разворачивается в список пользователей в обработчике выбора?
- [ ] `searchable` оставлен выключенным, если поиск по группе не нужен?
- [ ] `allowView` задан осознанно с учетом модуля `intranet`?
- [ ] Модуль `socialnetwork` установлен?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-user.md — провайдер `user`.
- @docs/ui/entity-selector/dialog-events.md — обработка выбора.
