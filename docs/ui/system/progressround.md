---
title: "Круговой индикатор ProgressRound"
description: "Класс ProgressRound из ui.progressround: диаметр и толщина линии, цвета кольца, статусы PERCENT, COUNTER, INCIRCLE, подписи и пример кольца."
ai_summary: "ProgressRound создает кольцо с параметрами value, maxValue, width (диаметр, по умолчанию 100), lineSize (толщина, по умолчанию 5), color и statusType. Размер задают только в конструкторе: setWidth() и setLineSize() не меняют готовое кольцо. Статус может стоять над кольцом или внутри: INCIRCLE, INCIRCLECOUNTER."
tags: [bitrix, ui, progress, progressround, javascript]
---

# Круговой индикатор ProgressRound

## Описание

`ProgressRound` из `ui.progressround` создает кольцо прогресса. Порядок работы такой же, как с полосой: создайте объект, разместите его на странице и передавайте новое значение в метод `update()`.

## Границы

- Покрывает: `ProgressRound` — `value`, `maxValue`, `width`, `lineSize`, `color`, `statusType` и значения `ProgressRound.Status`.
- Не покрывает: Air Design, вращение и методы кольца, горизонтальную полосу.
- Смежное — `@docs/ui/system/progressround-air.md`; полоса — `@docs/ui/system/progressbar.md`.

## Как выбрать

- Если статус должен стоять над кольцом — `PERCENT` или `COUNTER`.
- Если статус должен стоять внутри кольца — `INCIRCLE` или `INCIRCLECOUNTER`.
- Если нужна закрашенная дорожка — `setFill(true)` после создания.

## Параметры

Заполнение:

- `value` — текущее значение. Конструктор принимает только число, любое другое значение заменяет на `0`. По умолчанию `0`.
- `maxValue` — предельное значение, которому соответствует замкнутое кольцо. По умолчанию `100`.

Размер:

- `width` — диаметр кольца в пикселях. По умолчанию `100`.
- `lineSize` — толщина линии в пикселях. По умолчанию `5`, с `useAirDesign: true` — `8`.

Оформление: `color` из `ProgressRound.Color` (по умолчанию `PRIMARY`), `colorBar` — собственный цвет линии, `colorTrack` — собственный цвет дорожки, `useAirDesign` — оформление Air Design.

Статус и подписи: `statusType`, `textBefore` — подпись над кольцом, `textAfter` — подпись под кольцом. Поведение: `rotation` — вращение кольца.

Класс рисует окружность внутри квадрата со стороной `width` и уменьшает радиус на половину толщины, чтобы линия не выходила за границы.

Цвет `ProgressRound.Color`: `PRIMARY` (по умолчанию), `SUCCESS`, `WARNING`, `DANGER`, `DEFAULT`. Последний по виду не отличается от `PRIMARY`. Дорожка под линией всегда серая; метод `setFill(true)` красит ее в оттенок текущего цвета набора. Параметр `fill` конструктор не читает.

`ProgressRound.Status`:

| Значение | Описание |
| --- | --- |
| `NONE` | Без статуса. Значение по умолчанию |
| `PERCENT` | Доля выполнения в процентах над кольцом |
| `COUNTER` | Счетчик вида `9 / 25` над кольцом |
| `INCIRCLE` | Доля выполнения в процентах в центре кольца |
| `INCIRCLECOUNTER` | Счетчик вида `9 / 25` в центре кольца |

Проценты округляются до целого и ограничиваются сотней. В счетчике оба числа округляются, текущее значение не показывается больше предельного. Блок статуса внутри кольца ограничен шириной круга, поэтому подбирайте диаметр под длину числа.

## Пример

```js
import { ProgressRound } from 'ui.progressround';

const round = new ProgressRound({
    value: 0,
    maxValue: 25,
    width: 64,
    lineSize: 6,
    color: ProgressRound.Color.SUCCESS,
    statusType: ProgressRound.Status.INCIRCLE,
});

round.renderTo(document.getElementById('progress-container'));
round.update(9);
```

## Антипаттерны

### ❌ Смена диаметра у готового кольца
```js
// ПЛОХО
round.setWidth(120);
```
**Почему плохо:** разметку кольца класс создает один раз; `setWidth()` и `setLineSize()` меняют только свойства объекта и на созданный индикатор не влияют.
**Как надо:** задавать `width` и `lineSize` в конструкторе.

### ❌ lineSize больше половины диаметра
```js
// ПЛОХО
const round = new ProgressRound({ width: 40, lineSize: 30 });
```
**Почему плохо:** конструктор не ограничивает толщину половиной диаметра: при `lineSize` больше половины `width` кольцо превращается в сплошной круг, а при значении больше `width` браузер не нарисует окружность.
**Как надо:** держать `lineSize` меньше половины `width`; метод `setLineSize()` такое ограничение делает сам.

### ❌ Ожидание fill из конструктора
```js
// ПЛОХО
const round = new ProgressRound({ value: 20, fill: true });
```
**Почему плохо:** параметр `fill` конструктор не читает, дорожка останется серой.
**Как надо:** вызывать `round.setFill(true)` после создания.

## Чек-лист

- [ ] Задаются ли `width` и `lineSize` в конструкторе?
- [ ] Меньше ли `lineSize` половины `width`?
- [ ] Вызывается ли `setFill(true)`, а не параметр `fill` в конструкторе?
- [ ] Выбран ли `statusType` из `ProgressRound.Status`?
- [ ] Подобран ли диаметр под длину числа внутри кольца?

## Связанные разделы

- @docs/ui/system/progressround-air.md — Air Design, вращение и методы.
- @docs/ui/system/progress-overview.md — выбор индикатора.
- @docs/ui/system/progressbar.md — горизонтальная полоса.
