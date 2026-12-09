---
title: "Параметры ItemOptions"
description: "ItemOptions Dialog: обязательные id и entityId, title и subtitle, аватар, бейджи, ссылка, вкладки, searchable, deselectable и children."
ai_summary: "ItemOptions описывает элемент диалога; id и entityId обязательны. title, subtitle, supertitle и caption принимают строку или TextNodeOptions, avatar задает изображение, badges — бейджи. tabs привязывает элемент к вкладкам, searchable включает клиентский поиск, deselectable разрешает снять выбор, children задает дочерние элементы дерева."
tags: [bitrix, ui, entity-selector, dialog, item-options, javascript]
---

# Параметры ItemOptions

## Описание

`ItemOptions` описывает элемент диалога. Параметры `id` и `entityId` обязательны: без них элемент нельзя однозначно идентифицировать и связать с типом объекта.

Данные для отображения можно задать в параметрах элемента или в параметрах конкретного DOM-узла. Если параметры заданы только у элемента, все его DOM-узлы используют одно и то же название, подзаголовок, аватар и другие визуальные данные.

## Границы

- Покрывает: `ItemOptions` — обязательные `id` и `entityId`, `title`, `subtitle`, `caption`, `avatar`, `badges`, `tabs`, `children`, `searchable`.
- Не покрывает: JS-класс `Item`, `TextNodeOptions`, `CaptionOptions` и `BadgesOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-options.md`: источники элементов.
- Смежное — `@docs/ui/entity-selector/options.md`: `TextNodeOptions` и `AvatarOptions`.

## Как выбрать

- Если элементы известны на странице — передавайте полные объекты в `items`.
- Если элементы загружаются с сервера — передавайте пары в `preselectedItems`.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `number` или `string` | Идентификатор элемента внутри типа объекта |
| `entityId` | `string` | Идентификатор типа объекта. Значение приводится к нижнему регистру |
| `entityType` | `string` | Тип элемента внутри объекта. По умолчанию `default` |
| `title` | `string` или `TextNodeOptions` | Основной текст элемента |
| `subtitle` | `string` или `TextNodeOptions` | Дополнительный текст |
| `supertitle` | `string` или `TextNodeOptions` | Текст над заголовком |
| `caption` | `string` или `TextNodeOptions` | Подпись элемента |
| `captionOptions` | `CaptionOptions` | Параметры подписи |
| `avatar` | `string` | Путь к изображению |
| `avatarOptions` | `AvatarOptions` | Параметры аватара |
| `textColor` | `string` | Цвет текста |
| `link` | `string` | Ссылка элемента. Можно использовать `#id#` и `#element_id#` |
| `linkTitle` | `string` или `TextNodeOptions` | Текст ссылки |
| `badges` | `ItemBadgeOptions[]` | Бейджи элемента |
| `badgesOptions` | `BadgesOptions` | Общие параметры бейджей |
| `tagOptions` | `Object` | Параметры тега для этого элемента |
| `tabs` | `string` или `string[]` | Вкладки, на которых нужно показать элемент |
| `searchable` | `boolean` | Включает элемент в клиентский поиск. По умолчанию `true` |
| `saveable` | `boolean` | Разрешает сохранять элемент в недавних. По умолчанию `true` |
| `deselectable` | `boolean` | Разрешает снять выбор. По умолчанию `true` |
| `selected` | `boolean` | Отмечает элемент выбранным при создании. По умолчанию `false` |
| `hidden` | `boolean` | Скрывает элемент. По умолчанию `false` |
| `locked` | `boolean` | Блокирует элемент. По умолчанию `false` |
| `children` | `ItemOptions[]` | Дочерние элементы |
| `nodeOptions` | `ItemNodeOptions` | Параметры DOM-узла элемента |
| `customData` | `Object` | Дополнительные данные сценария |
| `contextSort` | `number` | Сортировка элемента в текущем контексте |
| `globalSort` | `number` | Сортировка элемента в глобальном контексте |
| `sort` | `number` | Пользовательское поле сортировки |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    items: [
        {
            id: 1,
            entityId: 'project',
            title: 'Проект внедрения',
            subtitle: 'Запуск в этом квартале',
            link: '/projects/#id#/',
            tabs: 'projects',
            badges: [
                {
                    title: 'Новый',
                    bgColor: '#e7f5ff',
                    textColor: '#1d6fd6',
                },
            ],
            children: [
                {
                    id: 2,
                    entityId: 'project',
                    title: 'Поддержка сайта',
                },
            ],
        },
    ],
});
```

## Антипаттерны

### ❌ `entityId` в другом регистре, чем у провайдера
```js
// ПЛОХО: сервер ищет провайдера по идентификатору
{ id: 1, entityId: 'Project', title: 'Проект' }
```
**Почему плохо:** `entityId` приводится к нижнему регистру, но настройки провайдера и `entities[].id` могут не совпасть с ожидаемым значением, и элемент не свяжется с типом объекта.
**Как надо:** использовать один и тот же идентификатор в нижнем регистре во всех настройках.

### ❌ `hidden: true` вместо фильтрации на сервере

```js
{ id: 1, entityId: 'user', title: 'Уволенный', hidden: true }
```
**Почему плохо:** скрытый элемент все равно передается на клиент и может участвовать в поиске или истории.
**Как надо:** не отдавать недоступные элементы из провайдера или исключать их фильтром.

### ❌ `selected: true` для серверных элементов

```js
{ id: 1, entityId: 'user', title: 'Иван', selected: true }
```
**Почему плохо:** серверные элементы загружаются асинхронно, и локальный флаг выбранного состояния не гарантирует восстановление выбора.
**Как надо:** передавать пары в `preselectedItems`.

## Чек-лист

- [ ] У каждого элемента заданы `id` и `entityId` в нижнем регистре?
- [ ] `entityId` совпадает с `entities[].id` того же типа?
- [ ] Серверные выбранные элементы передаются в `preselectedItems`, а не через `selected: true`?
- [ ] Для недоступных элементов используется фильтр провайдера, а не `hidden: true`?
- [ ] `link` собирается из поддерживаемых плейсхолдеров `#id#` или `#element_id#`?

## Связанные разделы

- @docs/ui/entity-selector/dialog-options.md — источники элементов.
- @docs/ui/entity-selector/options.md — `TextNodeOptions` и `AvatarOptions`.
- @docs/ui/entity-selector/options-caption-badges.md — подписи и бейджи.
- @docs/ui/entity-selector/dialog-item-class.md — методы `Item`.
