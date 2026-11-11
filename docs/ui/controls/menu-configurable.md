---
title: "Настраиваемое меню ui.menu-configurable"
description: "Класс Menu из ui.menu-configurable: открытие меню рядом с кнопкой, параметры items, bindElement, maxVisibleItems, maxWidth и описание пунктов."
ai_summary: "Menu показывает выпадающий список с группами «Видимые» и «Скрытые», где пользователь перетаскивает пункты. Конструктор принимает items, id, bindElement, maxVisibleItems, maxWidth. Пункт описывают полями id, text, html, isHidden. open() возвращает Promise с {items} или {isCanceled: true}."
tags: [bitrix, ui, menu-configurable, javascript, menu]
---

# Настраиваемое меню ui.menu-configurable

## Описание

Настраиваемое меню — выпадающий список, в котором пользователь сам задает состав и порядок пунктов. Пункты разделены на две группы: «Видимые» и «Скрытые». Пользователь перетаскивает пункты между группами и внутри группы, а затем нажимает «Сохранить» или «Отмена».

Такое меню открывают рядом с кнопкой настройки панели или списка, когда пользователю нужно убрать лишние элементы и расставить остальные в нужном порядке. Расширение показывает меню и возвращает выбор пользователя. Применить новый состав к интерфейсу и сохранить его — задача разработчика.

В Bitrix Framework за настраиваемое меню отвечает расширение `ui.menu-configurable` с единственным классом `Menu`.

```php
\Bitrix\Main\UI\Extension::load('ui.menu-configurable');
```

Вместе с расширением подключаются `main.core`, `main.core.events`, `main.popup` и `ui.draganddrop.draggable`.

```js
import { Menu } from 'ui.menu-configurable';
```

Класс с именем `Menu` есть и в `main.popup`. Если нужны оба, задайте псевдоним: `import { Menu as MenuConfigurable } from 'ui.menu-configurable';`. Вне модульного JavaScript класс доступен как `BX.UI.MenuConfigurable.Menu`.

## Параметры

- `items` — массив пунктов меню. Обязательный: без него меню не соберется.
- `id` — идентификатор меню. Без него класс создаст служебный идентификатор со случайным числом. Значение должно быть уникальным: `MenuManager` из `main.popup` хранит меню по идентификатору и для занятого значения вернет уже созданное меню.
- `bindElement` — DOM-элемент, рядом с которым открывается меню.
- `maxVisibleItems` — максимальное число пунктов в группе «Видимые». Если не передан или не больше нуля, число не ограничено.
- `maxWidth` — максимальная ширина меню в пикселях, только число.

Других параметров окна конструктор не принимает: в `main.popup` уходят только идентификатор, пункты, элемент привязки и `maxWidth`.

Пункт описывают поля: `id` (нужен каждому пункту, по нему собирается результат), `text` (HTML экранируется), `html` (строка или DOM-элемент; при наличии `text` не используется), `isHidden` (`true` помещает пункт в «Скрытые»).

## Пример

```js
import { Menu as MenuConfigurable } from 'ui.menu-configurable';

const settingsButton = document.getElementById('columns-settings');

const menu = new MenuConfigurable({
    id: 'document-columns-menu',
    bindElement: settingsButton,
    items: [
        {
            id: 'title',
            text: 'Название',
        },
        {
            id: 'status',
            text: 'Статус',
        },
        {
            id: 'priority',
            text: 'Приоритет',
            isHidden: true,
        },
    ],
});

settingsButton.addEventListener('click', () => {
    menu.open().then((result) => {
        if (result.isCanceled)
        {
            return;
        }

        console.log(result.items);
    });
});
```

`open()` показывает меню рядом с `bindElement`. Чтобы открыть меню у другого элемента, передайте его в `open()`; новая привязка действует до ближайшей пересборки меню.

## Антипаттерны

### ❌ onclick, href и disabled в пункте меню
```js
// ПЛОХО: обработчик и ссылка не появятся
items: [{ id: 'edit', text: 'Изменить', onclick: handleEdit, href: '/edit/' }]
```
**Почему плохо:** из параметров пункта расширение передает в `main.popup` только `id`, `text` и `html`; `onclick`, `href`, `disabled` и вложенное меню в разметку не попадут.
**Как надо:** использовать настраиваемое меню только для перестановки и скрытия пунктов, а действия выполнять в другом меню.

### ❌ id, занятый другим меню
```js
// ПЛОХО: вернется уже созданное меню
new MenuConfigurable({ id: 'main-menu', items });
```
**Почему плохо:** `MenuManager` хранит меню по идентификатору и для занятого значения вернет уже созданное меню, а не новое.
**Как надо:** задавать уникальный `id` для каждого меню или не передавать `id`, чтобы класс сгенерировал значение сам.

### ❌ Недоверенная разметка в html
```js
// ПЛОХО
items: [{ id: 'x', html: userInput }]
```
**Почему плохо:** значение `html` вставляется как разметка; пользовательские данные в ней дают XSS.
**Как надо:** передавать только доверенную разметку, а текст экранировать, например через `Text.encode()`.

## Связанные разделы

- @docs/ui/controls/menu-configurable-events.md — результат выбора, события и обновление состава.
- @docs/ui/controls/buttons-menu.md — меню обычной кнопки.
- @docs/ui/controls/select.md — выпадающий список выбора значения.
