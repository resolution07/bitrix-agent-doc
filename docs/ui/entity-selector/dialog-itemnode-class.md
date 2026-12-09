---
title: "Класс ItemNode в Dialog"
description: "ItemNode: DOM-узел элемента в вкладке или ветке дерева, методы getItem, getTab, getChildren, expand, focus, loadChildren и highlight."
ai_summary: "ItemNode представляет DOM-узел элемента в конкретной вкладке или ветке дерева; диалог создает узлы автоматически. Методы getItem и getTab возвращают элемент и вкладку, getChildren и loadChildren работают с деревом, expand и collapse раскрывают ветку, focus и isFocused управляют фокусом, highlight подсвечивает найденный текст."
tags: [bitrix, ui, entity-selector, dialog, itemnode, tree, javascript]
---

# Класс ItemNode в Dialog

## Описание

`ItemNode` представляет DOM-узел элемента в конкретной вкладке или ветке дерева. Диалог создает узлы автоматически.

Несколько DOM-узлов нужны, когда один и тот же элемент показывается на разных вкладках или в разных ветках древовидного списка. Обычно к `ItemNode` обращаются для работы с деревом, фокусом, раскрытием дочерних элементов или собственным отображением узла.

## Границы

- Покрывает: `ItemNode` — `getItem()`, `getTab()`, `getChildren()`, `loadChildren()`, `expand()`, `collapse()`, `focus()`, `highlight()`.
- Не покрывает: класс `Item`, вкладку `Tab` и параметры `nodeOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-item-class.md`: класс `Item`.
- Смежное — `@docs/ui/entity-selector/dialog-tab-class.md`: вкладка и корневой узел.

## Как выбрать

- Если узел статический — `expand()` можно вызывать сразу.
- Если узел динамический — сначала `loadChildren()`, затем `expand()`.

## Параметры

**Связи и дерево**

| Метод | Что делает |
| --- | --- |
| `getItem()` | Возвращает элемент узла. Для корневого узла вкладки возвращает `null` |
| `getTab()` | Возвращает вкладку узла |
| `getParentNode()` | Возвращает родительский узел |
| `getChildren()` | Возвращает дочерние узлы |
| `hasChildren()` | Возвращает `true`, если есть дочерние узлы |
| `getFirstChild()` / `getLastChild()` | Первый и последний дочерний узел |
| `getNextSibling()` / `getPreviousSibling()` | Соседние узлы |
| `isRoot()` | Возвращает `true`, если узел корневой |
| `getDepthLevel()` | Возвращает глубину в дереве |
| `isDynamic()` / `setDynamic(flag)` | Динамическая загрузка дочерних элементов |
| `isLoaded()` / `loadChildren()` | Состояние и загрузка дочерних элементов |

**Состояние и фокус**

| Метод | Что делает |
| --- | --- |
| `isOpen()` / `setOpen(flag)` | Состояние раскрытия |
| `expand()` / `collapse()` | Раскрывает и сворачивает узел |
| `select()` / `deselect()` | Визуальный выбор узла |
| `focus()` / `unfocus()` / `isFocused()` | Управление фокусом узла |
| `click()` | Обрабатывает клик по узлу |
| `setHidden(flag)` / `isHidden()` | Видимость узла |
| `lock()` / `unlock()` | Визуальная блокировка |
| `scrollIntoView()` | Прокручивает список к узлу |

**Отображение**

| Метод | Что делает |
| --- | --- |
| `getTitle()` / `setTitle(title)` | Заголовок узла |
| `getAvatar()` / `setAvatar(avatar)` | Аватар узла |
| `getLink()` / `setLink(link)` | Ссылка узла |
| `setHighlights(highlights)` / `getHighlights()` | Фрагменты для подсветки |
| `highlight()` | Применяет подсветку найденного текста |

## Пример

```js
const nodes = dialog.getEntityItems('department');

nodes.forEach((node) => {
    node.expand();
    node.scrollIntoView();
});
```

## Антипаттерны

### ❌ `getItem()` без проверки корневого узла
```js
// ПЛОХО: у корневого узла вкладки getItem() вернет null
const item = node.getItem();
item.select();
```
**Почему плохо:** для корневого узла вкладки метод возвращает `null`, и обращение к элементу приводит к ошибке.
**Как надо:** проверять `isRoot()` или результат `getItem()` перед работой с элементом.

### ❌ Раскрытие узла без загрузки дочерних элементов

```js
node.expand();
```
**Почему плохо:** у динамического узла дочерние элементы появляются только после `loadChildren()`.
**Как надо:** проверять `isDynamic()` и `isLoaded()` перед раскрытием.

### ❌ Изменение данных через `ItemNode.setTitle()`

```js
node.setTitle('Новый заголовок');
```
**Почему плохо:** заголовок меняется только у конкретного узла, а данные элемента и другие вкладки остаются прежними.
**Как надо:** менять данные через `Item.setTitle()`, если изменение должно быть общим.

## Чек-лист

- [ ] Перед `getItem()` проверяется `isRoot()` или результат на `null`?
- [ ] У динамического узла вызывается `loadChildren()` до `expand()`?
- [ ] Заголовок меняется через `Item`, если изменение должно быть общим?
- [ ] `setHidden()` не используется вместо отбора элементов?

## Связанные разделы

- @docs/ui/entity-selector/dialog-item-class.md — класс `Item`.
- @docs/ui/entity-selector/dialog-tab-class.md — вкладка и корневой узел.
- @docs/ui/entity-selector/dialog-item-options.md — параметры `nodeOptions` и `children`.
