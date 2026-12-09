---
title: "Разделенная кнопка SplitButton"
description: "SplitButton из ui.buttons: основная часть и часть меню, параметры mainButton, menuButton, menuTarget, switcher, состояния и методы управления."
ai_summary: "SplitButton состоит из основной кнопки и кнопки меню. Принимает параметры Button, кроме tag, round и ButtonState. menuTarget задает привязку меню: MAIN — ко всей кнопке, MENU — к правой части. switcher заменяет правую кнопку переключателем. Методы getMainButton, getMenuButton, getSwitcher, setText, setState, setDisabled."
tags: [bitrix, ui, buttons, splitbutton, javascript]
---

# Разделенная кнопка SplitButton

## Описание

`SplitButton` создает кнопку из двух частей: основной кнопки и кнопки меню. Основная часть выполняет главное действие, а правая часть открывает меню.

`SplitButton` принимает параметры `Button`, кроме `tag`, `round` и `ButtonState`. Для него используйте состояния `SplitButtonState`.

## Границы

- Покрывает: `SplitButton`, параметры `mainButton`, `menuButton`, `menuTarget`, `switcher`, состояния `SplitButtonState` и методы частей кнопки.
- Не покрывает: одиночную кнопку `Button`, состояния `ButtonState`, PHP-вариант разделенной кнопки.
- Смежное — `@docs/ui/controls/buttons-states.md`, `@docs/ui/controls/buttons-php.md`.

## Как выбрать

- Главное действие с набором дополнительных — `SplitButton`; одно действие — `Button`.
- Меню ко всей кнопке — `menuTarget: MAIN`; только к правой части — `MENU`.
- Правая часть как переключатель — параметр `switcher`, а не `menuButton`.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `mainButton` | `object` | Параметры основной части: `onclick`, `events`, `link`, `disabled`, `props`, `dataset`, `className` |
| `menuButton` | `object` | Параметры правой части, которая открывает меню. Тот же набор, что у `mainButton` |
| `menuTarget` | `SplitSubButtonType` | Привязка меню: `MAIN` — ко всей разделенной кнопке, `MENU` — к правой части. По умолчанию `MAIN` |
| `switcher` | `true`, `object` | Заменяет правую кнопку переключателем. Объект принимает параметры `ui.switcher` |
| `state` | `SplitButtonState` | Состояние всей кнопки или отдельной части |

Если передать `switcher: true` или объект настроек переключателя, вместо кнопки меню будет создана часть с переключателем. Получить переключатель можно через `getSwitcher()`.

Методы: `getMainButton()` и `getMenuButton()` возвращают части кнопки, `getSwitcherButton()` — часть с переключателем, `getSwitcher()` — объект переключателя, `getMenuTarget()` — часть, к которой привязано меню, `setText()`, `getText()`, `setCounter()`, `getCounter()`, `setLeftCounter()`, `setRightCounter()`, `setLink()`, `getLink()`, `setState()`, `setDisabled()`.

## Пример

```js
import {
    SplitButton,
    ButtonColor,
    SplitSubButtonType,
} from 'ui.buttons';

const splitButton = new SplitButton({
    text: 'Создать',
    color: ButtonColor.PRIMARY,
    menuTarget: SplitSubButtonType.MENU,
    mainButton: {
        onclick: () => {
            console.log('Создать объект');
        },
    },
    menu: {
        items: [
            {
                id: 'create-task',
                text: 'Создать задачу',
                onclick: () => {
                    console.log('Создать задачу');
                },
            },
            {
                id: 'create-event',
                text: 'Создать событие',
                onclick: () => {
                    console.log('Создать событие');
                },
            },
        ],
    },
});

const container = document.getElementById('create-container');
if (container)
{
    splitButton.renderTo(container);
}
```

## Антипаттерны

### ❌ ButtonState для SplitButton
```js
// ПЛОХО
splitButton.setState(ButtonState.WAITING);
```
**Почему плохо:** `SplitButton` не принимает `ButtonState`; для него предусмотрен `SplitButtonState`, где общее состояние и состояния частей различаются префиксами `MAIN_` и `MENU_`.
**Как надо:** передавать `SplitButtonState.WAITING` или `MAIN_WAITING`/`MENU_WAITING`, если нужно изменить только часть.

### ❌ Параметр tag для SplitButton
```js
// ПЛОХО
new SplitButton({ text: 'Создать', tag: ButtonTag.LINK });
```
**Почему плохо:** `SplitButton` принимает параметры `Button`, кроме `tag`, `round` и `ButtonState` — переданный тег не применится.
**Как надо:** задавать ссылку через `mainButton.link`, а не через общий `tag`.

## Чек-лист

- [ ] Состояния заданы `SplitButtonState`, а не `ButtonState`?
- [ ] Параметр `tag` не передан в `SplitButton`?
- [ ] `menuTarget` соответствует месту привязки меню?
- [ ] Ссылка задана через `mainButton.link`, а не общим `tag`?
- [ ] При `switcher` переключатель получен через `getSwitcher()`?

## Связанные разделы

- @docs/ui/controls/buttons-states.md — состояния `Button` и `SplitButton`.
- @docs/ui/controls/buttons-parameters.md — параметры, общие для кнопок.
- @docs/ui/controls/buttons-php.md — разделенная кнопка в PHP.
