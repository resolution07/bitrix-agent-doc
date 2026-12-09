---
title: "Цвет, размер и тег кнопки"
description: "Значения ButtonColor для кнопок без Air Design, размеры ButtonSize, теги ButtonTag и стандартные иконки ButtonIcon в ui.buttons."
ai_summary: "ButtonColor задает цвет кнопки без Air Design: PRIMARY, SUCCESS, DANGER, SECONDARY, LINK, LIGHT, AI, COLLAB и другие. ButtonSize дает шесть размеров от EXTRA_LARGE до EXTRA_EXTRA_SMALL. ButtonTag задает тег BUTTON, LINK, SUBMIT, INPUT или DIV. ButtonIcon содержит стандартные иконки, строковый идентификатор берет иконку из ui.icon-set.api.core."
tags: [bitrix, ui, buttons, color, size, javascript]
---

# Цвет, размер и тег кнопки

## Описание

Для кнопки без `Air Design` оформление задают `ButtonColor`, `ButtonSize`, `ButtonIcon` и `ButtonTag`. Значения передаются в конструктор `Button` или в сеттеры `setColor()`, `setSize()`, `setIcon()`.

## Границы

- Покрывает: `ButtonColor`, `ButtonSize`, `ButtonTag`, `ButtonIcon` и сеттеры `setColor()`, `setSize()`, `setIcon()` для кнопок без Air Design.
- Не покрывает: стили Air-кнопки `AirButtonStyle`, счетчики, полный набор иконок `ui.icon-set`.
- Смежное — `@docs/ui/controls/buttons-parameters.md`, `@docs/ui/controls/buttons-air-design.md`.

## Как выбрать

- Обычная кнопка — цвет из `ButtonColor`; Air-кнопка — стиль из `AirButtonStyle`.
- Нужен тег ссылки — `ButtonTag.LINK`; `SPAN` отдельный тег не создает.

## Параметры

Цвет `ButtonColor`:

| Значение | Описание |
| --- | --- |
| `PRIMARY` | Основная голубая кнопка с заливкой |
| `PRIMARY_DARK` | Темный вариант основной голубой кнопки |
| `PRIMARY_BORDER` | Основная кнопка без заливки, с цветной рамкой |
| `SUCCESS` | Зеленая кнопка с заливкой для сохранения, создания или подтверждения |
| `SUCCESS_DARK` | Темный вариант зеленой кнопки |
| `SUCCESS_LIGHT` | Светлый вариант зеленой кнопки |
| `DANGER` | Красная кнопка с заливкой для удаления и других критичных действий |
| `DANGER_DARK` | Темный вариант красной кнопки |
| `DANGER_LIGHT` | Светлый вариант красной кнопки |
| `SECONDARY` | Голубая кнопка с менее контрастной заливкой для вторичного действия |
| `SECONDARY_LIGHT` | Светлый вариант вторичной голубой кнопки |
| `WARNING_LIGHT` | Светлая желтая кнопка для предупреждения |
| `LINK` | Кнопка без заливки и рамки, оформленная как текстовое действие |
| `LIGHT` | Нейтральная кнопка без заливки и рамки |
| `LIGHT_BORDER` | Нейтральная кнопка без заливки, с серой рамкой |
| `BASE_LIGHT` | Нейтральная кнопка со светло-серой заливкой |
| `AI` | Фиолетовая кнопка для AI-сценариев |
| `COLLAB` | Зеленая кнопка для сценариев совместной работы |
| `CURTAIN_PRIMARY` | Основная голубая кнопка с контрастной рамкой для выезжающей панели |
| `CURTAIN_WARNING` | Полупрозрачная кнопка с белым текстом и рамкой для выезжающей панели |

`ButtonSize` задает размер кнопки: `EXTRA_LARGE`, `LARGE`, `MEDIUM`, `SMALL`, `EXTRA_SMALL`, `EXTRA_EXTRA_SMALL`.

`ButtonTag` задает тег: `BUTTON`, `LINK`, `SUBMIT`, `INPUT` или `DIV`. Значение `SPAN` экспортируется, но в текущей реализации не создает отдельный тег `span`.

`ButtonIcon` содержит стандартные иконки для действий, статусов, навигации, связи, файлов и бизнес-процессов. Строковый идентификатор добавляет иконку из расширения `ui.icon-set.api.core`. Полный набор описан в статье об иконках.

## Пример

```js
import { Button, ButtonColor, ButtonSize, ButtonIcon } from 'ui.buttons';

const deleteButton = new Button({
    text: 'Удалить',
    color: ButtonColor.DANGER,
    size: ButtonSize.SMALL,
    icon: ButtonIcon.DELETE,
});
```

## Антипаттерны

### ❌ Цвет Air-кнопки через ButtonColor
```js
// ПЛОХО
const button = new Button({
    text: 'Сохранить',
    useAirDesign: true,
    color: ButtonColor.SUCCESS,
});
```
**Почему плохо:** Vue-компонент и Air-кнопки используют `AirButtonStyle`; `ButtonColor` не задает стиль Air-оформления.
**Как надо:** при `useAirDesign: true` передавать `style: AirButtonStyle.FILLED_SUCCESS`.

### ❌ Ожидание тега SPAN
```js
// ПЛОХО
const button = new Button({ text: 'Метка', tag: ButtonTag.SPAN });
```
**Почему плохо:** значение `SPAN` экспортируется, но в текущей реализации не создает отдельный тег `span` — разметка будет отличаться от ожидаемой.
**Как надо:** использовать поддерживаемые теги `BUTTON`, `LINK`, `SUBMIT`, `INPUT`, `DIV`.

## Чек-лист

- [ ] Цвет задан константой `ButtonColor`, а не произвольной строкой HEX?
- [ ] Размер выбран из `ButtonSize`?
- [ ] Тег входит в `BUTTON`, `LINK`, `SUBMIT`, `INPUT`, `DIV`?
- [ ] Air-кнопке не передан `ButtonColor` вместо `AirButtonStyle`?
- [ ] Иконка взята из `ButtonIcon` или строкой из `ui.icon-set.api.core`?

## Связанные разделы

- @docs/ui/controls/buttons-parameters.md — параметры конструктора.
- @docs/ui/controls/buttons-air-design.md — стили Air-кнопки.
- @docs/ui/icons/icon-sets.md — наборы иконок.
