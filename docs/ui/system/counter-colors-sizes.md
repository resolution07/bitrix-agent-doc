---
title: "Цвет, размер и стиль счетчика"
description: "Наборы значений счетчика ui.cnt: CounterColor для режима без Air Design, CounterSize с высотами, CounterStyle для Air Design и правило их совместимости."
ai_summary: "CounterColor (DANGER, WARNING, SUCCESS, PRIMARY, GRAY, LIGHT, WHITE, DARK, THEME) действует без Air Design. CounterSize задает высоту: SMALL 13/14 px, MEDIUM 16 px, LARGE 19/18 px. CounterStyle задает фон, текст и границу в Air Design. Цвет и стиль не работают вместе: style задает фон только с useAirDesign, color — без него."
tags: [bitrix, ui, counter, color, size, air-design]
---

# Цвет, размер и стиль счетчика

## Описание

Оформление счетчика собирается из трех наборов значений. Цвет и стиль отвечают за заливку и относятся к разным режимам, размер работает в обоих.

Цвет и стиль не работают вместе. С `useAirDesign: true` фон счетчика задает `style`, а `color` на него не влияет. Без Air Design работает `color`, а `style` не применяется.

## Границы

- Покрывает: `CounterColor`, `CounterSize` с высотами SMALL, MEDIUM, LARGE и `CounterStyle` для Air Design, а также правило их совместимости.
- Не покрывает: параметры конструктора счетчика, методы изменения, счетчик кнопки.
- Смежное — `@docs/ui/system/counter.md`; счетчик кнопки — `@docs/ui/controls/buttons-counters.md`.

## Как выбрать

- Если Air Design включен — фон задает `style`, а `color` не действует.
- Если Air Design выключен — цвет задает `color`, а `style` не применяется.
- Если фон темный — подходят `LIGHT`, `WHITE` и `DARK`, иначе основные цвета.

## Параметры

`CounterColor` — действует, когда Air Design выключен:

| Значение | Описание |
| --- | --- |
| `DANGER` | Красный цвет для ошибок, просроченных элементов и критичных значений |
| `WARNING` | Желтый цвет для предупреждений и значений, которые требуют внимания |
| `SUCCESS` | Зеленый цвет для успешных состояний и завершенных действий |
| `PRIMARY` | Основной акцентный цвет интерфейса |
| `GRAY` | Серый нейтральный цвет для второстепенной информации |
| `LIGHT` | Белая заливка с серой обводкой и темным текстом |
| `WHITE` | Белая заливка со светло-серым текстом |
| `DARK` | Полупрозрачная светлая подложка для темного фона |
| `THEME` | Цвет, который зависит от текущей темы интерфейса |

Значения `LIGHT`, `WHITE` и `DARK` рассчитаны на темный фон.

`CounterSize` определяет высоту счетчика и размер шрифта:

| Значение | Высота без Air Design | Высота с Air Design |
| --- | --- | --- |
| `SMALL` | 13 px | 14 px |
| `MEDIUM` | 16 px | 16 px |
| `LARGE` | 19 px | 18 px |

`CounterStyle` задает сочетание фона, текста и границы в режиме Air Design:

| Значение | Описание |
| --- | --- |
| `FILLED_EXTRA` | Плотная градиентная заливка с белым текстом |
| `FILLED` | Плотная заливка в основной палитре. Значение по умолчанию в JavaScript |
| `FILLED_INVERTED` | Инвертированный вариант основной заливки |
| `FILLED_ALERT` | Плотная заливка для ошибки. Значение по умолчанию в PHP |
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
import { Counter, CounterSize, CounterStyle } from 'ui.cnt';

const counter = new Counter({
    useAirDesign: true,
    style: CounterStyle.FILLED_WARNING,
    size: CounterSize.SMALL,
    value: 0,
    hideIfZero: true,
});

counter.renderTo(document.getElementById('counter-container'));
counter.update(5);
```

## Антипаттерны

### ❌ color и style одновременно
```js
// ПЛОХО
const counter = new Counter({
    useAirDesign: true,
    color: CounterColor.DANGER,
    style: CounterStyle.FILLED_SUCCESS,
});
```
**Почему плохо:** с `useAirDesign: true` фон задает `style`, а `color` на него не влияет — результат окажется не тем, который ожидался по цвету.
**Как надо:** в Air Design выбирать только `style`, без Air Design — только `color`.

### ❌ Ожидание стиля без Air Design
```js
// ПЛОХО
const counter = new Counter({ style: CounterStyle.FILLED_WARNING });
```
**Почему плохо:** без `useAirDesign: true` стиль не применяется, счетчик останется в обычном оформлении.
**Как надо:** включать `useAirDesign: true` или задавать цвет через `CounterColor`.

## Чек-лист

- [ ] Не переданы ли `color` и `style` одновременно?
- [ ] Включен ли `useAirDesign`, если используется `CounterStyle`?
- [ ] Выбран ли размер из `CounterSize`, а не произвольное число?
- [ ] Учтено ли, что `LIGHT`, `WHITE` и `DARK` рассчитаны на темный фон?
- [ ] Проверена ли высота счетчика в обоих режимах: с Air Design и без?

## Связанные разделы

- @docs/ui/system/counter.md — создание счетчика и параметры.
- @docs/ui/system/counter-methods.md — методы изменения оформления.
- @docs/ui/controls/buttons-counters.md — счетчик кнопки.
