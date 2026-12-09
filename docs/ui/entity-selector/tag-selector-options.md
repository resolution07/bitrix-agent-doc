---
title: "Параметры TagSelectorOptions и TagItemOptions"
description: "TagSelectorOptions: items, dialogOptions, multiple, readonly, locked, кнопки и оформление тегов; TagItemOptions: id, entityId, title, avatar."
ai_summary: "Все параметры TagSelectorOptions необязательны. Для выбора через диалог передают dialogOptions, для локальных тегов — items. multiple по умолчанию true, showAddButton — true, showTextBox — false. TagItemOptions требует id и entityId; title, avatar, цвета и deselectable задают вид и поведение конкретного тега."
tags: [bitrix, ui, entity-selector, tag-selector, options, javascript]
---

# Параметры TagSelectorOptions и TagItemOptions

## Описание

В конструктор `TagSelector` передается объект `TagSelectorOptions`. Для начальных тегов внутри него используется структура `TagItemOptions`.

Все параметры `TagSelectorOptions` необязательны. Для выбора тегов через диалог передайте `dialogOptions`. Для локальных начальных тегов используйте `items`. Если параметр не указан и для него не описано значение по умолчанию, селектор использует стандартное поведение.

## Границы

- Покрывает: `TagSelectorOptions` — `items`, `dialogOptions`, `multiple`, `readonly`, `locked`, кнопки, оформление; `TagItemOptions` — `id`, `entityId`, `title`, `avatar`.
- Не покрывает: методы `TagSelector`, класс `TagItem` и общие `TextNodeOptions`.
- Смежное — `@docs/ui/entity-selector/tag-selector.md`: создание и связь с диалогом.
- Смежное — `@docs/ui/entity-selector/tag-selector-methods.md`: методы селектора.

## Как выбрать

- Если теги выбираются через диалог — передавайте `dialogOptions`.
- Если теги известны локально — передавайте `items`.
- Если форму нужно показать без изменения выбора — `readonly`.
- Если поле нужно временно заблокировать — `locked`.

## Параметры

**TagSelectorOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | Идентификатор селектора |
| `items` | `TagItemOptions[]` | Начальные теги |
| `dialogOptions` | `DialogOptions` | Параметры связанного `Dialog` |
| `multiple` | `boolean` | Разрешает несколько тегов. По умолчанию `true` |
| `readonly` | `boolean` | Запрещает изменение выбранных тегов. По умолчанию `false` |
| `locked` | `boolean` | Блокирует интерактивность селектора. По умолчанию `false` |
| `deselectable` | `boolean` | Разрешает удалять теги. По умолчанию `true` |
| `showAddButton` | `boolean` | Показывает кнопку добавления. По умолчанию `true` |
| `showCreateButton` | `boolean` | Показывает кнопку создания. По умолчанию `false` |
| `showTextBox` | `boolean` | Показывает текстовое поле. По умолчанию `false` |
| `addButtonCaption` | `string` | Текст кнопки добавления |
| `addButtonCaptionMore` | `string` | Текст кнопки добавления, когда теги уже есть |
| `createButtonCaption` | `string` | Текст кнопки создания |
| `placeholder` | `string` | Текст в пустом текстовом поле |
| `maxHeight` | `number` | Максимальная высота селектора |
| `textBoxAutoHide` | `boolean` | Скрывает текстовое поле, когда оно не используется |
| `textBoxWidth` | `string` или `number` | Ширина текстового поля |
| `tagAvatar` | `string` | Аватар тега по умолчанию |
| `tagAvatarOptions` | `AvatarOptions` | Параметры аватара тега |
| `tagMaxWidth` | `number` | Максимальная ширина тега |
| `tagTextColor` | `string` | Цвет текста тега |
| `tagBgColor` | `string` | Цвет фона тега |
| `tagFontWeight` | `string` | Насыщенность шрифта тега |
| `tagClickable` | `boolean` | Делает тег кликабельным |
| `events` | `Object` | Обработчики событий селектора |

**TagItemOptions**

`TagItemOptions` описывает один тег. Параметры `id` и `entityId` обязательны: конструктор требует непустую строку в `entityId`.

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string`, `number` | Идентификатор тега внутри типа объекта |
| `entityId` | `string` | Идентификатор типа объекта |
| `entityType` | `string` | Тип элемента внутри объекта. По умолчанию `default` |
| `title` | `string` или `TextNodeOptions` | Текст тега |
| `avatar` | `string` | Путь к аватару |
| `avatarOptions` | `AvatarOptions` | Параметры аватара |
| `textColor` | `string` | Цвет текста |
| `bgColor` | `string` | Цвет фона |
| `fontWeight` | `string` | Насыщенность шрифта |
| `link` | `string` | Ссылка тега |
| `onclick` | `Function` | Обработчик клика по тегу |
| `clickable` | `boolean` | Делает тег кликабельным |
| `maxWidth` | `number` | Максимальная ширина тега |
| `deselectable` | `boolean` | Разрешает удалить тег |
| `animate` | `boolean` | Включает анимацию появления тега |
| `customData` | `Object` | Дополнительные данные сценария |

## Пример

```js
const selector = new TagSelector({
    multiple: true,
    tagBgColor: '#e7f5ff',
    tagTextColor: '#1d6fd6',
    items: [
        {
            id: 1,
            entityId: 'user',
            title: 'Иван Петров',
            deselectable: false,
            customData: {
                role: 'owner',
            },
        },
    ],
});
```

## Антипаттерны

### ❌ Тег без `entityId` или с пустой строкой
```js
// ПЛОХО: конструктор требует непустой entityId
items: [{ id: 1, entityId: '', title: 'Иван Петров' }]
```
**Почему плохо:** без типа объекта тег нельзя связать с элементом диалога и провайдером.
**Как надо:** передавать непустой `entityId`, совпадающий с `entities[].id`.

### ❌ Глобальные цвета через `TagItemOptions` для всех тегов

```js
items: [
    { id: 1, entityId: 'user', title: 'Иван', bgColor: '#e7f5ff' },
    { id: 2, entityId: 'user', title: 'Мария', bgColor: '#e7f5ff' },
]
```
**Почему плохо:** настройка повторяется в каждом элементе и расходится при изменении дизайна.
**Как надо:** задавать общие значения в `tagTextColor`, `tagBgColor` и `tagAvatarOptions`.

## Чек-лист

- [ ] У каждого тега непустой `entityId`, совпадающий с `entities[].id`?
- [ ] Общие цвета и аватар заданы параметрами селектора, а не каждым тегом?
- [ ] `readonly` или `locked` выбраны по смыслу задачи?
- [ ] `dialogOptions` содержит существующий `targetNode`?

## Связанные разделы

- @docs/ui/entity-selector/tag-selector.md — создание и связь с диалогом.
- @docs/ui/entity-selector/tag-selector-methods.md — методы селектора.
- @docs/ui/entity-selector/options.md — `TextNodeOptions` и `AvatarOptions`.
