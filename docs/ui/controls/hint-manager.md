---
title: "Подсказка UI.Hint: динамическая разметка и свой менеджер"
description: "Методы BX.UI.Hint init и createNode для динамической разметки, createInstance с параметрами attributeName, className, popup и popupParameters."
ai_summary: "BX.UI.Hint.init(context) инициализирует подсказки в новом DOM-узле по атрибуту data-hint, createNode(text) создает готовый узел с иконкой. createInstance(options) собирает отдельный менеджер с собственными атрибутом, классами и всплывающим окном."
tags: [bitrix, ui, hint, javascript, popup]
---

# Подсказка UI.Hint: динамическая разметка и свой менеджер

## Описание

Метод `BX.UI.Hint.init(context)` находит элементы с атрибутом `data-hint` внутри переданного DOM-узла и инициализирует подсказки. Используйте его после добавления новой разметки на страницу.

Для динамической разметки класс `ui-hint` не обязателен: метод `init()` ищет элементы по атрибуту `data-hint`.

Если нужен готовый DOM-узел со стандартной иконкой, создайте его через `BX.UI.Hint.createNode(text)`.

Метод `BX.UI.Hint.createInstance(options)` создает отдельный менеджер подсказок. Он нужен, если стандартные атрибуты или оформление не подходят для конкретного блока интерфейса.

## Границы

- Покрывает: `BX.UI.Hint.init(context)`, `createNode(text)`, `createInstance(options)` и параметры отдельного менеджера подсказок.
- Не покрывает: HTML-атрибуты статической разметки, Vue-директиву и компонент подсказки.
- Смежное — `@docs/ui/controls/hint-markup.md`, `@docs/ui/controls/hint-vue.md`.

## Как выбрать

- Статическая разметка — глобальный менеджер; свои атрибуты и окно — `createInstance()`.
- Нужна стандартная иконка — `createNode()`; инициализация готовой разметки — `init()`.

## Параметры

Параметры менеджера передаются в объекте `options`:

- `id` — идентификатор всплывающего окна подсказки.
- `attributeName` — имя атрибута с текстом подсказки. По умолчанию `data-hint`.
- `attributeInitName` — атрибут, которым отмечается инициализированный элемент. По умолчанию `data-hint-init`.
- `className` — класс элементов подсказки. По умолчанию `ui-hint`.
- `classNameIcon` — класс стандартной иконки. По умолчанию `ui-hint-icon`.
- `content` — DOM-узел для содержимого всплывающего окна.
- `popup` — готовый экземпляр `BX.PopupWindow`.
- `popupParameters` — дополнительные параметры компонента `main.popup`, которые передаются во всплывающее окно подсказки.

Если `content` не является DOM-узлом или `popup` не является экземпляром `BX.PopupWindow`, метод вызовет ошибку.

## Пример

Инициализация подсказки на динамически добавленном элементе:

```javascript
import { Dom, Tag } from 'main.core';

const container = document.getElementById('settings-container');

Dom.append(
    Tag.render`<span data-hint="Настройка применяется к новым задачам."></span>`,
    container,
);

BX.UI.Hint.init(container);
```

Готовый узел с иконкой:

```javascript
import { Dom } from 'main.core';

const hintNode = BX.UI.Hint.createNode('Настройка применяется после сохранения формы.');

Dom.append(hintNode, document.getElementById('settings-title'));
```

Отдельный менеджер со своим атрибутом и классами:

```javascript
const hintManager = BX.UI.Hint.createInstance({
    attributeName: 'data-settings-hint',
    className: 'settings-hint',
    classNameIcon: 'settings-hint-icon',
});

hintManager.init(document.getElementById('settings-container'));
```

## Антипаттерны

### ❌ Повторная инициализация всей страницы
```javascript
// ПЛОХО
BX.UI.Hint.init(document.body);
```
**Почему плохо:** метод обходит все узлы страницы, хотя нужен только новый фрагмент; на больших страницах это лишняя работа.
**Как надо:** передавать в `init()` контейнер, в который добавлена разметка.

### ❌ Свой менеджер с теми же атрибутами, что у глобального
```javascript
// ПЛОХО
BX.UI.Hint.createInstance({ attributeName: 'data-hint', className: 'ui-hint' });
```
**Почему плохо:** глобальный менеджер уже обработал эти элементы, и подсказки начнут конфликтовать.
**Как надо:** задавать уникальные `attributeName` и `className` для своего блока.

### ❌ Передача строки в `content`
```javascript
// ПЛОХО
BX.UI.Hint.createInstance({ content: '<div>Текст</div>' });
```
**Почему плохо:** параметр принимает только DOM-узел, иначе метод выбрасывает ошибку.
**Как надо:** создавать узел через `document.createElement()` или `Tag.render`.

## Чек-лист

- [ ] `init()` получает только контейнер с новой разметкой, а не `document.body`?
- [ ] У отдельного менеджера уникальные `attributeName` и `className`?
- [ ] В `content` передан DOM-узел, а не строка?
- [ ] В `popup` передан экземпляр `BX.PopupWindow`?
- [ ] `init()` вызывается после вставки динамической разметки?

## Связанные разделы

- @docs/ui/controls/hint-markup.md — атрибуты статической разметки.
- @docs/ui/controls/hint-vue.md — подсказки для Vue 3.
- @docs/ui/main/popup-options.md — параметры всплывающего окна подсказки.
