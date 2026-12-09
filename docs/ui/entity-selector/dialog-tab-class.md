---
title: "Класс Tab в Dialog"
description: "JS-класс Tab: id и title вкладки, getRootNode, setStub, header и footer, видимость, выбор, блокировка и показ аватаров."
ai_summary: "new Tab(dialog, tabOptions) создает вкладку; параметр id обязателен. getRootNode() возвращает корневой узел дерева элементов, setStub() и getStub() управляют заглушкой, setFooter() и disableDefaultFooter() — подвалом. isVisible и setVisible управляют видимостью, select и isSelected — активностью, lock и unlock — блокировкой."
tags: [bitrix, ui, entity-selector, dialog, tab, javascript]
---

# Класс Tab в Dialog

## Описание

`new Tab(dialog, tabOptions)` создает вкладку. Параметр `id` обязателен. Обычно вкладки передают в `DialogOptions.tabs`, и диалог создает их сам; класс нужен, когда вкладку добавляют методом `Dialog.addTab()` или меняют после создания.

`getRootNode()` возвращает корневой узел дерева элементов вкладки. Через него строят обход элементов и работают с деревом.

## Границы

- Покрывает: JS-класс `Tab` — `getId()`, `getRootNode()`, `setStub()`, `setHeader()`, `setFooter()`, `setVisible()`, `select()`, `lock()`.
- Не покрывает: структуру `TabOptions`, системные вкладки и класс `ItemNode`.
- Смежное — `@docs/ui/entity-selector/dialog-tab-options.md`: параметры вкладки.
- Смежное — `@docs/ui/entity-selector/dialog-tabs.md`: вкладки диалога.

## Как выбрать

- Если вкладка нужна при создании диалога — передавайте ее в `DialogOptions.tabs`.
- Если вкладка добавляется позже — используйте `Dialog.addTab(new Tab(dialog, ...))`.

## Параметры

**Идентификация и вид**

| Метод | Что делает |
| --- | --- |
| `getId()` | Возвращает идентификатор вкладки |
| `getDialog()` | Возвращает диалог вкладки |
| `getRootNode()` | Возвращает корневой узел дерева элементов |
| `setTitle(title)` / `getTitle()` | Название вкладки |
| `setIcon(icon)` / `getIcon(state)` | Иконка вкладки для состояния |
| `setBgColor(color)` / `getBgColor(state)` | Цвет фона |
| `setTextColor(color)` / `getTextColor(state)` | Цвет текста |
| `setItemMaxDepth(depth)` / `getItemMaxDepth()` | Максимальная глубина вложенности |
| `setShowAvatars(flag)` / `shouldShowAvatars()` | Показ аватаров на вкладке |

**Заглушка, заголовок и футер**

| Метод | Что делает |
| --- | --- |
| `getStub()` / `setStub(stub, stubOptions)` | Заглушка вкладки |
| `getHeader()` / `setHeader(content, options)` | Заголовок вкладки |
| `canShowDefaultHeader()` / `enableDefaultHeader()` / `disableDefaultHeader()` | Стандартный заголовок |
| `getFooter()` / `setFooter(content, options)` | Футер вкладки |
| `canShowDefaultFooter()` / `enableDefaultFooter()` / `disableDefaultFooter()` | Стандартный футер |

**Состояние**

| Метод | Что делает |
| --- | --- |
| `isVisible()` / `setVisible(flag)` | Видимость вкладки |
| `select()` / `deselect()` / `isSelected()` | Активность вкладки |
| `hover()` / `unhover()` / `isHovered()` | Состояние наведения |
| `lock()` / `unlock()` / `isLocked()` | Блокировка вкладки |
| `isRendered()` | Признак отрисовки |

## Пример

```js
const tab = dialog.addTab(new Tab(dialog, {
    id: 'projects',
    title: 'Проекты',
}));

tab.setStub(true, {
    title: 'Проекты не найдены',
    subtitle: 'Создайте проект или измените фильтр',
});

tab.disableDefaultFooter();
```

## Антипаттерны

### ❌ Вкладка без `id`
```js
// ПЛОХО: идентификатор обязателен
const tab = new Tab(dialog, { title: 'Проекты' });
```
**Почему плохо:** без `id` элемент нельзя привязать к вкладке через `ItemOptions.tabs`, а диалог не сможет найти вкладку методами `getTab()` и `selectTab()`.
**Как надо:** задавать уникальный `id` каждой вкладке.

### ❌ Отключение стандартного футера без своего

```js
tab.disableDefaultFooter();
```
**Почему плохо:** `disableDefaultFooter()` убирает подвал, и действия вкладки исчезают.
**Как надо:** передавать `setFooter()` вместе с отключением стандартного футера.

### ❌ `setItemMaxDepth()` после загрузки дерева

```js
tab.setItemMaxDepth(2);
```
**Почему плохо:** уже построенное дерево может не перестроиться и останется с прежней глубиной.
**Как надо:** задавать глубину в `TabOptions` до первой загрузки элементов.

## Чек-лист

- [ ] Вкладка создается с уникальным `id`?
- [ ] При `disableDefaultFooter()` задан свой футер через `setFooter()`?
- [ ] `setItemMaxDepth()` вызывается до загрузки дерева?
- [ ] Элементы привязываются к существующему `id` вкладки?

## Связанные разделы

- @docs/ui/entity-selector/dialog-tab-options.md — параметры вкладки.
- @docs/ui/entity-selector/dialog-tabs.md — вкладки диалога.
- @docs/ui/entity-selector/dialog-itemnode-class.md — узлы дерева.
