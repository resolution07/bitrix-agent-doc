---
title: "Параметры TabOptions"
description: "TabOptions Dialog: id и title вкладки, visible, itemMaxDepth, itemOrder, иконка и цвета, stub, header, footer и showAvatars."
ai_summary: "TabOptions описывает вкладку диалога. id и title задают идентификатор и название, itemMaxDepth ограничивает глубину вложенности, itemOrder задает сортировку по полю. stub и stubOptions настраивают заглушку, header и footer — собственные шапку и подвал. showDefaultHeader и showDefaultFooter управляют стандартными блоками."
tags: [bitrix, ui, entity-selector, dialog, tab-options, javascript]
---

# Параметры TabOptions

## Описание

`TabOptions` описывает вкладку диалога. Вкладки передаются в параметр `tabs` и группируют элементы по идентификатору: элемент попадает на вкладку, если его `tabs` содержит `TabOptions.id`.

Параметры вкладки позволяют изменить заголовок, порядок элементов, иконку и цвета, а также заменить стандартные шапку и подвал.

## Границы

- Покрывает: `TabOptions` — `id`, `title`, `visible`, `itemMaxDepth`, `itemOrder`, иконку, цвета, `stub`, `header`, `footer`, `showAvatars`.
- Не покрывает: JS-класс `Tab`, системные вкладки `recents` и `search`, `HeaderOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-tabs.md`: вкладки и системные вкладки.
- Смежное — `@docs/ui/entity-selector/dialog-tab-class.md`: методы `Tab`.

## Как выбрать

- Если нужен стандартный заголовок вкладки — оставляйте `showDefaultHeader: true`.
- Если нужен свой заголовок — `showDefaultHeader: false` и параметр `header`.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | Идентификатор вкладки |
| `title` | `string` или `TextNodeOptions` | Название вкладки |
| `visible` | `boolean` | Показывает вкладку. По умолчанию `true` |
| `itemMaxDepth` | `number` | Максимальная глубина вложенных элементов. По умолчанию `5` |
| `itemOrder` | `Object` | Порядок элементов на вкладке |
| `icon` | `string` или `Object` | Иконка вкладки. По умолчанию системная иконка-стрелка вправо |
| `textColor` | `string` или `Object` | Цвет текста |
| `bgColor` | `string` или `Object` | Цвет фона |
| `stub` | `boolean`, `string` или `Function` | Заглушка вкладки |
| `stubOptions` | `Object` | Параметры заглушки |
| `header` | `Object`, `Function`, `HTMLElement` или `string` | Заголовок вкладки |
| `headerOptions` | `Object` | Параметры заголовка |
| `showDefaultHeader` | `boolean` | Показывает стандартный заголовок. По умолчанию `true` |
| `footer` | `Object`, `Function`, `HTMLElement` или `string` | Футер вкладки |
| `footerOptions` | `Object` | Параметры футера |
| `showDefaultFooter` | `boolean` | Показывает стандартный футер. По умолчанию `true` |
| `showAvatars` | `boolean` | Показывает аватары элементов на вкладке |

`itemOrder` принимает объект, где ключ — поле элемента, а значение — направление сортировки `asc` или `desc`. Например: `{ title: 'asc' }`.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    tabs: [
        {
            id: 'projects',
            title: 'Проекты',
            visible: true,
            itemOrder: { title: 'asc' },
            itemMaxDepth: 3,
            showAvatars: false,
            stub: true,
            stubOptions: {
                title: 'Проекты не найдены',
                subtitle: 'Создайте проект или измените фильтр',
                arrow: true,
            },
            footer: '<span class="ui-selector-footer-link ui-selector-footer-link-add">Создать проект</span>',
        },
    ],
});
```

В примере вкладка сортирует элементы по заголовку, ограничивает глубину дерева тремя уровнями, отключает аватары и показывает заглушку с футером.

## Антипаттерны

### ❌ `showDefaultHeader: false` без своего заголовка
```js
// ПЛОХО: вкладка остается без заголовка
tabs: [{ id: 'projects', title: 'Проекты', showDefaultHeader: false }]
```
**Почему плохо:** стандартный заголовок скрыт, а собственный не задан — пользователь не видит, на какой вкладке находится.
**Как надо:** передавать `header` вместе с отключением стандартного заголовка.

### ❌ `itemMaxDepth` меньше реальной вложенности

```js
tabs: [{ id: 'tree', title: 'Структура', itemMaxDepth: 1 }]
```
**Почему плохо:** дочерние элементы глубже лимита не отображаются, и дерево выглядит обрезанным.
**Как надо:** согласовывать `itemMaxDepth` со структурой данных или не ограничивать глубину без необходимости.

### ❌ Сортировка по несуществующему полю

```js
itemOrder: { priority: 'asc' }
```
**Почему плохо:** `itemOrder` по полю, которого нет у элементов, не дает ожидаемого порядка.
**Как надо:** использовать поле, которое есть в `ItemOptions` или `customData`.

## Чек-лист

- [ ] `id` вкладки уникален и совпадает со значением в `items[].tabs`?
- [ ] При `showDefaultHeader: false` задан собственный `header`?
- [ ] `itemMaxDepth` соответствует реальной вложенности данных?
- [ ] `itemOrder` сортирует по полю, которое есть у элементов?

## Связанные разделы

- @docs/ui/entity-selector/dialog-tabs.md — вкладки и системные вкладки.
- @docs/ui/entity-selector/dialog-tab-class.md — методы `Tab`.
- @docs/ui/entity-selector/dialog-footer.md — футер диалога и вкладки.
