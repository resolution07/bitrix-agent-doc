---
title: "Методы Menu, MenuItem и MenuManager"
description: "Изменение меню main.popup: addMenuItem, removeMenuItem, getMenuItem, методы MenuItem, менеджер MenuManager и совместимость со старыми классами."
ai_summary: "Menu поддерживает show, close, destroy, addMenuItem, removeMenuItem, getMenuItem, getMenuItems и toggle. Пункт меняют методами MenuItem: setText, disable, enable, showSubMenu, closeSubMenu, destroySubMenu. MenuManager показывает только одно меню через show()."
tags: [bitrix, ui, popup, menu, javascript]
---

# Методы Menu, MenuItem и MenuManager

## Описание

После создания меню используйте методы `Menu`, чтобы показать его, закрыть или изменить список пунктов. Изменить уже созданный пункт можно через объект `MenuItem`, который возвращает `getMenuItem(itemId)`.

`MenuManager` хранит меню по идентификатору и показывает только одно текущее меню через `show()`. Метод `MenuManager.create(options)` требует `id`: если меню с таким `id` уже создано, вернется существующий экземпляр.

## Границы

- Покрывает: методы `Menu` (`show`, `close`, `destroy`, `addMenuItem`, `removeMenuItem`, `getMenuItem`), методы `MenuItem` и менеджер `MenuManager`.
- Не покрывает: создание меню и параметры пунктов.
- Смежное — `@docs/ui/main/popup-menu.md`; `@docs/ui/main/popup-manage.md`.

## Как выбрать

- Нужно одно текущее меню на странице — используйте `MenuManager`.
- Меню живет в конкретном обработчике — создавайте `new Menu()`.

## Параметры

Методы `Menu`:

- `show()` — показывает меню.
- `close()` — закрывает меню.
- `destroy()` — удаляет меню и вложенные меню.
- `getPopupWindow()` — возвращает внутренний экземпляр `Popup`.
- `addMenuItem(menuItemOptions, targetItemId)` — добавляет пункт; с `targetItemId` вставляет его перед указанным пунктом.
- `removeMenuItem(itemId, options)` — удаляет пункт; `options.destroyEmptyPopup` удаляет меню, если пунктов не осталось.
- `getMenuItem(itemId)` — возвращает пункт или `null`.
- `getMenuItems()` — возвращает массив пунктов.
- `toggle()` — переключает состояние меню.

Методы `MenuItem`:

- `setText(text, allowHtml)` — меняет текст; по умолчанию строка экранируется.
- `disable()` и `enable()` — неактивное и активное состояние.
- `showSubMenu()`, `closeSubMenu()`, `destroySubMenu()`, `getSubMenu()` — работа с вложенным меню.

Методы `MenuManager`: `show(options)`, `create(options)`, `getCurrentMenu()`, `getMenuById(id)`, `destroy(id)`.

## Пример

```js
import { Menu } from 'main.popup';

const menu = new Menu({
    id: 'dynamic-menu',
    bindElement: document.getElementById('dynamic-button'),
    items: [
        {
            id: 'refresh',
            text: 'Обновить',
        },
    ],
});

menu.addMenuItem({
    id: 'copy',
    text: 'Скопировать ссылку',
    onclick: () => {
        console.log('Ссылка скопирована');
    },
});

menu.show();
```

```js
const copyItem = menu.getMenuItem('copy');

if (copyItem)
{
    copyItem.setText('Ссылка скопирована');
    copyItem.disable();
}
```

## Антипаттерны

### ❌ Повторный `addMenuItem()` с тем же `id`
```js
// ПЛОХО
menu.addMenuItem({ id: 'copy', text: 'Копировать' });
menu.addMenuItem({ id: 'copy', text: 'Копировать еще раз' });
```
**Почему плохо:** метод не добавляет пункт, если в меню уже есть пункт с таким `id`, — обновления не произойдет.
**Как надо:** задавать уникальные идентификаторы или менять существующий пункт через `getMenuItem()`.

### ❌ `showSubMenu()` до показа родительского меню
```js
// ПЛОХО
menu.getMenuItem('move').showSubMenu();
```
**Почему плохо:** метод работает только когда родительское меню уже показано.
**Как надо:** сначала вызвать `menu.show()`, затем открывать вложенное меню.

### ❌ Использование `BX.PopupMenu` в новом коде
```js
// ПЛОХО
BX.PopupMenu.show('menu', button, items);
```
**Почему плохо:** `BX.PopupMenu` — алиас `MenuManager` для совместимости, он не дает типов и новых возможностей.
**Как надо:** импортировать `MenuManager` или `Menu` из `main.popup`.

## Исключения и legacy

- `BX.PopupMenu` — алиас `MenuManager` для совместимости: в новом коде импортируйте `Menu` или `MenuManager` из `main.popup`.

## Чек-лист

- [ ] `addMenuItem()` вызывается с уникальным `id`?
- [ ] Существующий пункт меняется через `getMenuItem()`, а не повторным добавлением?
- [ ] `showSubMenu()` вызывается после `menu.show()`?
- [ ] В новом коде не используется `BX.PopupMenu`?
- [ ] `destroyEmptyPopup` задан при удалении последнего пункта?

## Связанные разделы

- @docs/ui/main/popup-menu.md — создание меню и параметры пунктов.
- @docs/ui/main/popup-manage.md — методы и события окна `Popup`.
- @docs/ui/system/menu-methods.md — методы системного меню.
