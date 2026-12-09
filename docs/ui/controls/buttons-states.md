---
title: "Состояния кнопки"
description: "Состояния Button и SplitButton в ui.buttons: ButtonState, SplitButtonState, методы setState, setWaiting, setClocking, setDisabled и пример асинхронной операции."
ai_summary: "ButtonState задает состояния HOVER, ACTIVE, DISABLED, CLOCKING, WAITING, AI_WAITING. У SplitButton общее состояние применяется ко всей кнопке, префикс MAIN_ — к основной части, MENU_ — к части меню. Ожидание включают setWaiting() и setClocking(), они блокируют кнопку."
tags: [bitrix, ui, buttons, state, javascript]
---

# Состояния кнопки

## Описание

Состояние обычной кнопки задается значением `ButtonState`. Состояние разделенной кнопки задается значением `SplitButtonState`: общее состояние применяется ко всей кнопке, состояние с префиксом `MAIN_` — к основной части, с префиксом `MENU_` — к части меню.

## Границы

- Покрывает: `ButtonState`, `SplitButtonState`, методы `setState()`, `setDisabled()`, `setWaiting()`, `setClocking()` и их проверки.
- Не покрывает: счетчики, меню кнопки, полный список сеттеров оформления.
- Смежное — `@docs/ui/controls/buttons-methods.md`, `@docs/ui/controls/buttons-split.md`.

## Как выбрать

- Обычная кнопка — `ButtonState`; разделенная — `SplitButtonState`, включая `MAIN_` и `MENU_`.

## Параметры

`ButtonState`:

| Значение | Описание |
| --- | --- |
| `HOVER` | Состояние при наведении указателя на кнопку |
| `ACTIVE` | Активное состояние. Например, кнопка меню переходит в него, пока меню открыто |
| `DISABLED` | Неактивное состояние. Для включения и отключения используйте `setDisabled()` |
| `CLOCKING` | Состояние выполнения с индикатором времени. Управляется методом `setClocking()` |
| `WAITING` | Состояние ожидания выполнения операции. Управляется методом `setWaiting()` |
| `AI_WAITING` | Состояние ожидания выполнения AI-операции |

`SplitButtonState`: `HOVER`, `MAIN_HOVER`, `MENU_HOVER`, `ACTIVE`, `MAIN_ACTIVE`, `MENU_ACTIVE`, `DISABLED`, `MAIN_DISABLED`, `MENU_DISABLED`, `CLOCKING`, `WAITING`, `AI_WAITING`.

Методы управления состоянием: `setState(state)` устанавливает состояние или очищает его при `null`, `getState()` возвращает текущее состояние, `setActive(flag)`, `setHovered(flag)`, `setDisabled(flag)`, `setWaiting(flag)` и `setClocking(flag)` включают соответствующие режимы, `isActive()`, `isHover()`, `isDisabled()`, `isWaiting()` и `isClocking()` возвращают текущий статус. `setWaiting()` и `setClocking()` блокируют кнопку.

## Пример

```js
import { Button, ButtonColor, ButtonState } from 'ui.buttons';

const button = new Button({
    text: 'Экспорт',
    color: ButtonColor.PRIMARY,
});

button.setWaiting(true);

BX.ajax.runAction('example.Export.start')
    .then(() => {
        button.setWaiting(false);
        button.setText('Файл готов');
        button.setState(ButtonState.ACTIVE);
    })
    .catch(() => {
        button.setWaiting(false);
    })
;
```

## Антипаттерны

### ❌ Ручная установка DISABLED вместо setDisabled()
```js
// ПЛОХО
button.setState(ButtonState.DISABLED);
```
**Почему плохо:** включение и отключение кнопки возложено на `setDisabled()`: он согласован с `isDisabled()` и учитывает блокировку кликов. Ручная установка состояния `DISABLED` такого согласованного поведения не дает.
**Как надо:** вызывать `button.setDisabled(true)` и проверять `button.isDisabled()`.

### ❌ Кнопка не выходит из ожидания при ошибке
```js
// ПЛОХО
button.setWaiting(true);
BX.ajax.runAction('example.Export.start')
    .then(() => button.setText('Готово'));
```
**Почему плохо:** при ошибке запроса состояние ожидания не снимается, кнопка остается заблокированной с индикатором.
**Как надо:** снимать ожидание и в `catch`: `button.setWaiting(false)`.

## Чек-лист

- [ ] Отключение сделано через `setDisabled()`, а не `setState(DISABLED)`?
- [ ] Ожидание снимается и в `catch` асинхронной операции?
- [ ] Для `SplitButton` используется `SplitButtonState`?
- [ ] Состояние проверяется методами `isWaiting()` и `isDisabled()`?
- [ ] Для очистки состояния применяется `setState(null)`?

## Связанные разделы

- @docs/ui/controls/buttons-methods.md — полный список методов.
- @docs/ui/controls/buttons-split.md — разделенная кнопка и ее состояния.
- @docs/ui/controls/buttons-overview.md — создание кнопки.
