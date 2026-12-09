---
title: "Параметры DialogOptions: данные и поведение"
description: "DialogOptions Dialog: items, selectedItems, preselectedItems, undeselectedItems, multiple, поиск, preload и параметры всплывающего окна."
ai_summary: "DialogOptions описывает источники данных, режим выбора и поведение всплывающего окна. items задает локальные элементы, preselectedItems — пары entityId и id для серверной загрузки, undeselectedItems запрещает снятие выбора. multiple по умолчанию true, enableSearch и preload — false. targetNode, dropdownMode, autoHide и hideByEsc управляют окном."
tags: [bitrix, ui, entity-selector, dialog, options, javascript]
---

# Параметры DialogOptions: данные и поведение

## Описание

`DialogOptions` описывает окно выбора, источники элементов, режим выбора и поведение всплывающего окна. В конструктор `Dialog` передается объект `DialogOptions`; внутри него используются вложенные структуры для поиска, элементов, типов объектов и вкладок.

`ItemId` — пара `[entityId, id]`. В `entityId` передайте идентификатор типа объекта, в `id` — идентификатор элемента внутри этого типа.

## Границы

- Покрывает: `DialogOptions` для данных и поведения — `items`, `selectedItems`, `preselectedItems`, `undeselectedItems`, `multiple`, поиск и окно.
- Не покрывает: вид, заголовок, футер, `EntityOptions` и `ItemOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-options-appearance.md`: заголовок, вид и служебные параметры.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: параметры элемента.

## Как выбрать

- Если элементы известны на странице — передавайте их в `items`.
- Если элементы отмечены локально — передавайте полные объекты в `selectedItems`.
- Если элементы загружаются с сервера — передавайте пары `[entityId, id]` в `preselectedItems`.

## Параметры

**Источник данных**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `items` | `ItemOptions[]` | Добавляет локальные элементы без загрузки с сервера |
| `selectedItems` | `ItemOptions[]` | Выбранные элементы, которые уже переданы на странице |
| `preselectedItems` | `ItemId[]` | Пары `[entityId, id]`, которые нужно загрузить как заранее выбранные |
| `undeselectedItems` | `ItemId[]` | Пары `[entityId, id]`, с которых нельзя снять выбор |
| `tabs` | `TabOptions[]` | Создает вкладки диалога |
| `entities` | `EntityOptions[]` | Подключает типы объектов для загрузки и поиска |

**Поведение выбора**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `multiple` | `boolean` | Разрешает множественный выбор. По умолчанию `true` |
| `hideOnSelect` | `boolean` | Закрывает диалог после выбора элемента |
| `hideOnDeselect` | `boolean` | Закрывает диалог после снятия выбора |
| `addTagOnSelect` | `boolean` | Добавляет тег при выборе элемента в связанном `TagSelector` |
| `clearSearchOnSelect` | `boolean` | Очищает поисковую строку после выбора. По умолчанию `true` |

**Поиск и загрузка**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `enableSearch` | `boolean` | Включает строку поиска. По умолчанию `false` |
| `preload` | `boolean` | Загружает данные сразу при создании диалога. По умолчанию `false` |
| `searchOptions` | `SearchOptions` | Настраивает поисковую строку и создание элемента |
| `searchTabOptions` | `TabOptions` | Настраивает системную вкладку поиска |
| `recentTabOptions` | `TabOptions` | Настраивает системную вкладку недавних |

**Всплывающее окно**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `targetNode` | `HTMLElement` | DOM-элемент, рядом с которым открывается диалог |
| `dropdownMode` | `boolean` | Показывает диалог как выпадающий список |
| `autoHide` | `boolean` | Закрывает диалог при клике вне окна. По умолчанию `true` |
| `autoHideHandler` | `Function` | Проверяет, нужно ли закрыть диалог при внешнем клике |
| `hideByEsc` | `boolean` | Закрывает диалог по клавише Esc. По умолчанию `true` |
| `offsetTop` | `number` | Смещение по вертикали. По умолчанию `5` |
| `offsetLeft` | `number` | Смещение по горизонтали. По умолчанию `0` |
| `width` | `number` | Ширина диалога. По умолчанию `565` |
| `height` | `number` | Высота диалога. По умолчанию `420` |
| `cacheable` | `boolean` | Сохраняет окно для повторного открытия. По умолчанию `true` |
| `focusOnFirst` | `boolean` | Переводит фокус на первый элемент. По умолчанию `true` |
| `offsetAnimation` | `boolean` | Включает анимацию смещения. По умолчанию `true` |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    searchTabOptions: {
        stubOptions: {
            title: 'Ничего не найдено',
            subtitle: 'Измените поисковую строку',
        },
    },
    recentTabOptions: {
        title: 'Последние выбранные',
        itemMaxDepth: 1,
    },
});
```

## Антипаттерны

### ❌ `selectedItems` для серверных данных
```js
// ПЛОХО: полные элементы нужны только для локальных данных
selectedItems: [{ id: 1, entityId: 'user' }]
```
**Почему плохо:** `selectedItems` ожидает полные `ItemOptions`; для загрузки с сервера нужны только пары идентификаторов.
**Как надо:** использовать `preselectedItems: [['user', 1]]`.

### ❌ `autoHide: false` без собственной логики закрытия

```js
new Dialog({ targetNode: button, autoHide: false });
```
**Почему плохо:** диалог не закрывается кликом вне окна и может остаться открытым поверх интерфейса.
**Как надо:** оставлять `autoHide` включенным или реализовывать закрытие через `autoHideHandler`.

## Чек-лист

- [ ] Серверные выбранные элементы передаются парами в `preselectedItems`?
- [ ] `selectedItems` используется только для локальных полных элементов?
- [ ] При `autoHide: false` закрытие реализовано через `autoHideHandler`?
- [ ] `enableSearch` включен там, где поиск нужен сценарию?

## Связанные разделы

- @docs/ui/entity-selector/dialog-options-appearance.md — заголовок, вид и служебные параметры.
- @docs/ui/entity-selector/dialog-item-options.md — параметры элемента.
- @docs/ui/entity-selector/dialog-entity-options.md — параметры типа объекта.
