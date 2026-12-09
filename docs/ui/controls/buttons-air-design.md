---
title: "Air Design кнопок"
description: "Оформление Air Design в ui.buttons: параметр useAirDesign, стили AirButtonStyle, скругления, счетчики leftCounter и rightCounter, ограничения style."
ai_summary: "Air Design включается параметром useAirDesign: true. Стиль задается AirButtonStyle (FILLED, FILLED_SUCCESS, TINTED, OUTLINE, PLAIN и другие), счетчики — leftCounter/rightCounter. Без useAirDesign style и setStyle() не работают. Air-кнопка всегда сохраняет регистр текста."
tags: [bitrix, ui, buttons, air-design, javascript]
---

# Air Design кнопок

## Описание

Air Design включается параметром `useAirDesign: true`. Для Air-кнопок используйте `style` из `AirButtonStyle`, а счетчики задавайте через `leftCounter` или `rightCounter`. Для кнопок без Air Design используйте `color`, `size`, `icon`, `state` и `counter`.

## Границы

- Покрывает: `useAirDesign`, стили `AirButtonStyle`, счетчики `leftCounter` и `rightCounter`, скругления `removeLeftCorners`/`removeRightCorners` и поведение `noCaps`.
- Не покрывает: обычные кнопки без Air Design, значения `ButtonColor`, самостоятельный счетчик `Counter`.
- Смежное — `@docs/ui/controls/buttons-counters.md`, `@docs/ui/controls/buttons-colors.md`.

## Как выбрать

- Кнопка в оформлении Air Design — включайте `useAirDesign: true` и задавайте `style`.
- Обычная кнопка без Air Design — задавайте `color` из `ButtonColor`, а не `style`.
- Нужен счетчик у Air-кнопки — `leftCounter` или `rightCounter`; у обычной — `counter`.

## Параметры

- `useAirDesign` — включает оформление Air Design. По умолчанию `false`.
- `style` — стиль Air-кнопки из `AirButtonStyle`. При включенном Air Design по умолчанию используется `FILLED`.
- `leftCounter`, `rightCounter` — объекты `CounterOptions` для левого или правого счетчика. Работают только с `useAirDesign: true`.
- `removeLeftCorners`, `removeRightCorners` — убирают левые или правые скругления, если передать `true`.
- `noCaps` — для Air-кнопки всегда `true`: Air-кнопка сохраняет регистр текста, даже если передать `noCaps: false`.

Стили `AirButtonStyle`:

| Значение | Описание |
| --- | --- |
| `FILLED` | Основной стиль с плотной заливкой. Используется по умолчанию |
| `FILLED_SUCCESS` | Плотная заливка для успешного действия |
| `FILLED_ALERT` | Плотная заливка для критичного действия |
| `FILLED_COPILOT` | Плотная заливка для сценариев BitrixGPT |
| `FILLED_BOOST` | Акцентная градиентная заливка |
| `TINTED` | Светлая заливка для вторичного действия |
| `TINTED_ALERT` | Светлая заливка для критичного действия или предупреждения |
| `OUTLINE` | Контурный стиль с основным акцентом |
| `OUTLINE_ACCENT_1` | Контурный стиль с первым акцентным вариантом |
| `OUTLINE_ACCENT_2` | Контурный стиль со вторым акцентным вариантом |
| `OUTLINE_NO_ACCENT` | Нейтральный контурный стиль без акцентного цвета |
| `PLAIN` | Стиль без заливки и видимой рамки |
| `PLAIN_ACCENT` | Стиль без заливки с акцентным цветом содержимого |
| `PLAIN_NO_ACCENT` | Нейтральный стиль без заливки и акцентного цвета |
| `SELECTION` | Стиль для кнопки в сценарии выбора |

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
    onclick: () => {
        console.log('Согласование');
    },
});
```

## Антипаттерны

### ❌ style без useAirDesign
```js
// ПЛОХО
const button = new Button({
    text: 'Сохранить',
    style: AirButtonStyle.FILLED_SUCCESS,
});
```
**Почему плохо:** `style` не меняет кнопку без `useAirDesign: true`, а `setStyle()` у кнопки без Air Design не применяется.
**Как надо:** включать `useAirDesign: true` вместе со `style` либо использовать `color` для обычной кнопки.

### ❌ leftCounter/rightCounter на обычной кнопке
```js
// ПЛОХО
const button = new Button({
    text: 'Задачи',
    rightCounter: { value: 5 },
});
```
**Почему плохо:** счетчики `leftCounter` и `rightCounter` работают только с `useAirDesign: true`; без него они не отобразятся.
**Как надо:** для обычной кнопки использовать `counter`, для Air-кнопки — `leftCounter`/`rightCounter`.

### ❌ Ожидание нижнего регистра через noCaps: false
```js
// ПЛОХО
const button = new Button({
    text: 'Сохранить',
    useAirDesign: true,
    noCaps: false,
});
```
**Почему плохо:** Air-кнопка всегда сохраняет регистр текста, параметр `noCaps` на нее не влияет.
**Как надо:** учитывать поведение Air Design и не рассчитывать на преобразование регистра.

## Чек-лист

- [ ] Вместе со `style` или `setStyle()` передан `useAirDesign: true`?
- [ ] Счетчики `leftCounter` и `rightCounter` используются только у Air-кнопки?
- [ ] Код не рассчитывает на преобразование регистра через `noCaps: false`?
- [ ] Для кнопки без Air Design задан `color`, а не `style`?
- [ ] Стиль выбран из `AirButtonStyle`, а не произвольной строкой?

## Связанные разделы

- @docs/ui/controls/buttons-counters.md — счетчики кнопки, цвета и стили.
- @docs/ui/controls/buttons-colors.md — `ButtonColor` для кнопок без Air Design.
- @docs/ui/controls/buttons-overview.md — создание кнопки.
