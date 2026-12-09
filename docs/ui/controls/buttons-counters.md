---
title: "Счетчики кнопки"
description: "Счетчики Button в ui.buttons: параметр counter, объекты leftCounter и rightCounter, значения ButtonCounterColor и ButtonCounterStyle."
ai_summary: "Счетчик обычной кнопки задается параметром counter; значения 0, '0', пустая строка, null и false удаляют его. У Air-кнопки счетчики задаются объектами leftCounter и rightCounter с полями value, maxValue, style, color, useSymbolPercent. Кнопка строит счетчик на классе Counter из ui.cnt."
tags: [bitrix, ui, buttons, counter, javascript]
---

# Счетчики кнопки

## Описание

Кнопка может показывать числовой счетчик. У обычной кнопки для этого есть параметр `counter`, у Air-кнопки — объекты `leftCounter` и `rightCounter`. Кнопка строит счетчик на классе `Counter` из `ui.cnt`, а `ButtonCounterStyle` и `ButtonCounterColor` — те же наборы значений под другими именами.

## Границы

- Покрывает: параметр `counter`, объекты `leftCounter` и `rightCounter`, значения `ButtonCounterColor` и `ButtonCounterStyle` у кнопки.
- Не покрывает: самостоятельный счетчик `Counter` из `ui.cnt` и его PHP-класс, счетчики панели инструментов.
- Смежное — `@docs/ui/system/counter.md`, `@docs/ui/controls/buttons-methods.md`.

## Как выбрать

- Обычная кнопка — параметр `counter`; Air-кнопка — `leftCounter` или `rightCounter`.
- Нужно убрать счетчик — передайте `0`, `'0'`, пустую строку, `null` или `false`.

## Параметры

- `counter` — счетчик для кнопки без Air Design. Значения `0`, `'0'`, пустая строка, `null` и `false` удаляют счетчик. По умолчанию `null`.
- `leftCounter`, `rightCounter` — левый или правый счетчик Air-кнопки. Работает только с `useAirDesign: true`.

Объекты `leftCounter` и `rightCounter` принимают параметры счетчика:

| Параметр | Тип | Описание |
| --- | --- | --- |
| `value` | `number` | Значение счетчика. По умолчанию `0` |
| `maxValue` | `number` | Максимальное отображаемое значение. По умолчанию `99` |
| `style` | `ButtonCounterStyle` | Вариант оформления. По умолчанию `FILLED_ALERT` |
| `color` | `ButtonCounterColor` | Цвет счетчика. По умолчанию `DANGER` |
| `useSymbolPercent` | `boolean` | Добавляет знак процента к значению. По умолчанию `false` |

Цвет `ButtonCounterColor`: `DANGER`, `WARNING`, `SUCCESS`, `PRIMARY`, `GRAY`, `LIGHT`, `WHITE`, `DARK`, `THEME`.

Стиль `ButtonCounterStyle`:

| Значение | Описание |
| --- | --- |
| `FILLED_EXTRA` | Плотная градиентная заливка с белым текстом |
| `FILLED` | Плотная заливка в основной палитре |
| `FILLED_INVERTED` | Инвертированный вариант основной заливки |
| `FILLED_ALERT` | Плотная заливка для ошибки. Значение по умолчанию |
| `FILLED_ALERT_INVERTED` | Инвертированный вариант оформления ошибки |
| `FILLED_WARNING` | Плотная заливка для предупреждения |
| `FILLED_SUCCESS` | Плотная заливка для успешного состояния |
| `FILLED_SUCCESS_INVERTED` | Инвертированный вариант успешного состояния |
| `FILLED_NO_ACCENT` | Плотная нейтральная заливка без акцентного цвета |
| `FILLED_NO_ACCENT_INVERTED` | Инвертированная нейтральная заливка |
| `TINTED_NO_ACCENT` | Светлая нейтральная подложка без акцентного цвета |
| `OUTLINE_NO_ACCENT` | Нейтральное контурное оформление без плотной заливки |

## Пример

```js
import { Button, AirButtonStyle, ButtonCounterStyle } from 'ui.buttons';

const button = new Button({
    text: 'Согласовать',
    useAirDesign: true,
    style: AirButtonStyle.FILLED_SUCCESS,
    rightCounter: {
        value: 3,
        style: ButtonCounterStyle.FILLED_SUCCESS_INVERTED,
    },
});
```

Отдельный счетчик, его PHP-класс и обновление значения описаны в статье @docs/ui/system/counter.md.

## Антипаттерны

### ❌ counter вместо rightCounter у Air-кнопки
```js
// ПЛОХО
const button = new Button({
    text: 'Задачи',
    useAirDesign: true,
    counter: 5,
});
```
**Почему плохо:** параметр `counter` предназначен для кнопки без Air Design, у Air-кнопки счетчик задается объектами `leftCounter` и `rightCounter` — значение может не отобразиться.
**Как надо:** передавать `rightCounter: { value: 5 }` или `leftCounter` с нужными `style` и `color`.

### ❌ Счетчик на кнопке INPUT/SUBMIT
```js
// ПЛОХО
const button = new Button({ text: 'Отправить', tag: ButtonTag.SUBMIT, counter: 2 });
```
**Почему плохо:** кнопки с тегами `INPUT` и `SUBMIT` не поддерживают счетчик, он не отобразится.
**Как надо:** использовать `button` или ссылку.

## Чек-лист

- [ ] У Air-кнопки счетчик задан через `leftCounter` или `rightCounter`?
- [ ] Кнопки с тегами `INPUT` и `SUBMIT` не получили счетчик?
- [ ] Значения `value` и `maxValue` заданы осмысленно?
- [ ] Стиль и цвет взяты из `ButtonCounterStyle` и `ButtonCounterColor`?
- [ ] Для удаления счетчика передано одно из пустых значений?

## Связанные разделы

- @docs/ui/controls/buttons-air-design.md — Air Design и стили кнопки.
- @docs/ui/system/counter.md — самостоятельный компонент счетчика.
- @docs/ui/controls/buttons-methods.md — методы `setCounter()`, `setLeftCounter()`, `setRightCounter()`.
