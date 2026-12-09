---
title: "Меню и события кнопки"
description: "Меню кнопки ui.buttons: параметр menu с пунктами main.popup, методы getMenuWindow, bindEvent, unbindEvent, bindEvents и unbindEvents."
ai_summary: "Параметр menu принимает настройки меню из main.popup. Если в menu.items есть пункты, кнопка открывает меню по клику и становится активной на время показа. getMenuWindow() возвращает объект Menu. События подписываются через bindEvent, bindEvents и снимаются unbindEvent, unbindEvents."
tags: [bitrix, ui, buttons, menu, events, javascript]
---

# Меню и события кнопки

## Описание

Параметр `menu` принимает настройки меню из `main.popup`. Если в `menu.items` есть пункты, кнопка открывает меню по клику и переводит себя в активное состояние на время показа меню. Метод `getMenuWindow()` возвращает объект `Menu`, если нужно управлять созданным меню напрямую.

## Границы

- Покрывает: параметр `menu`, `getMenuWindow()`, подписку и отписку от DOM-событий методами `bindEvent`, `bindEvents`, `unbindEvent`, `unbindEvents`.
- Не покрывает: настраиваемое меню `ui.menu-configurable`, разделенную кнопку с меню.
- Смежное — `@docs/ui/controls/buttons-methods.md`, `@docs/ui/controls/buttons-split.md`.

## Как выбрать

- Нужно меню по клику — передавайте пункты в `menu.items`, а не показывайте попап вручную.

## Параметры

- `menu` — объект `MenuOptions` из `main.popup`. Пункты передаются в `menu.items`, у пункта есть `id`, `text` и `onclick`.
- `getMenuWindow()` — возвращает объект меню `Menu` или `null`.
- `bindEvent(eventName, fn)` — добавляет обработчик DOM-события.
- `unbindEvent(eventName)` — удаляет обработчик DOM-события.
- `bindEvents(events)` — добавляет обработчики из объекта, где ключ — имя DOM-события.
- `unbindEvents(eventNames)` — удаляет обработчики событий из массива имен.

## Пример

```js
import { Button, ButtonColor } from 'ui.buttons';

const actionsButton = new Button({
    text: 'Действия',
    color: ButtonColor.LIGHT_BORDER,
    menu: {
        items: [
            {
                id: 'edit',
                text: 'Редактировать',
                onclick: () => {
                    console.log('Редактировать');
                },
            },
            {
                id: 'delete',
                text: 'Удалить',
                onclick: () => {
                    console.log('Удалить');
                },
            },
        ],
    },
});

const container = document.getElementById('actions-container');
if (container)
{
    actionsButton.renderTo(container);
}
```

## Антипаттерны

### ❌ Показ меню вручную вместо параметра menu
```js
// ПЛОХО
const menu = new BX.Main.Popup({ /* ... */ });
new Button({ text: 'Действия', onclick: () => menu.show() });
```
**Почему плохо:** кнопка не узнает о меню: не включит визуальный признак `dropdown`, не перейдет в активное состояние и не даст `getMenuWindow()`.
**Как надо:** передавать настройки в `menu.items` — кнопка откроет меню сама и будет управлять состоянием.

### ❌ Подписка на событие без отписки
```js
// ПЛОХО
button.bindEvent('click', handleClick);
// компонент удален, обработчик остался
```
**Почему плохо:** при пересоздании кнопки обработчики накапливаются, и одно нажатие вызывает несколько действий.
**Как надо:** снимать обработчик через `unbindEvent('click')` или `unbindEvents([...])` при удалении кнопки.

## Чек-лист

- [ ] Меню задано через `menu.items`, а не ручным `popup.show()`?
- [ ] Для каждого `bindEvent` есть парный `unbindEvent` или `unbindEvents`?
- [ ] Пункты меню содержат `id`, `text` и `onclick`?
- [ ] Прямое управление меню идет через `getMenuWindow()`?
- [ ] Обработчики событий снимаются при удалении кнопки?

## Связанные разделы

- @docs/ui/controls/buttons-overview.md — создание кнопки.
- @docs/ui/controls/buttons-methods.md — остальные методы `Button`.
- @docs/ui/controls/buttons-split.md — разделенная кнопка с меню.
