---
title: "Кольцо: Air Design, вращение и методы"
description: "ProgressRound в Air Design: градиент, толщина 8 px, ограничения colorBar, вращение rotation, методы update, setColor, finish, destroy и завершение."
ai_summary: "useAirDesign: true дает кольцу градиентную заливку, скругленные концы и шрифты ui.system.typography; lineSize по умолчанию 8 px. В Air Design colorBar и colorTrack не действуют. rotation вращает кольцо до достижения maxValue. Методы: update, setColor, setColorBar, setFill, setRotation, finish, destroy."
tags: [bitrix, ui, progress, progressround, air-design, javascript]
---

# Кольцо: Air Design, вращение и методы

## Описание

Параметр `useAirDesign: true` включает оформление Air Design: линия кольца получает градиентную заливку и скругленные концы, дорожка — градиент и внутреннюю тень, а статус и подписи набираются шрифтами расширения `ui.system.typography`. Толщина линии по умолчанию вырастает с 5 px до 8 px.

Градиент класс подбирает по цвету из набора `ProgressRound.Color`: `SUCCESS`, `WARNING` и `DANGER` дают свой градиент, `PRIMARY` и `DEFAULT` — основной. Расширение подключает токены Air Design самостоятельно, отдельно загружать их не нужно. Метод `isAirDesign()` сообщает, включено ли оформление.

## Границы

- Покрывает: `useAirDesign` для `ProgressRound`, градиент, толщину линии, `rotation`, `isAirDesign()` и методы `update`, `setColor`, `finish`, `destroy`.
- Не покрывает: параметры кольца без Air Design, выбор между полосой и кольцом.
- Смежное — `@docs/ui/system/progressround.md`; типографика — `@docs/ui/system/typography.md`.

## Как выбрать

- Если нужны градиент и скругленные концы — `useAirDesign: true`.
- Если нужен свой цвет линии — обычный режим с `colorBar` и `colorTrack`.
- Если нужен индикатор без известного объема — `rotation: true` до `finish()`.

## Параметры

| Метод | Описание |
| --- | --- |
| `update(value)` | Записывает значение, ограничивает его предельным и перерисовывает кольцо |
| `setValue(value)` | Записывает значение и ограничивает его. Кольцо не перерисовывает |
| `getValue()` / `getMaxValue()` / `setMaxValue()` | Работа с текущим и предельным значением |
| `finish()` | Замыкает кольцо: вызывает `update()` с предельным значением |
| `isFinish()` | Сообщает, достигло ли значение предельного |
| `setWidth(value)` / `getWidth()` | Записывают и возвращают диаметр; готовое кольцо не меняют |
| `setLineSize(value)` / `getLineSize()` | Записывают толщину с ограничением половиной диаметра |
| `setColor(color)` | Меняет цвет на значение из `ProgressRound.Color` |
| `setColorBar(color)` / `setColorTrack(color)` | Задают собственные цвета линии и дорожки |
| `setFill(fill)` | Красит дорожку в оттенок текущего цвета или возвращает серый |
| `setRotation(rotation)` | Включает или выключает вращение |
| `setTextBefore(text)` / `setTextAfter(text)` | Меняют подписи, если они заданы в конструкторе |
| `setStatusType(type)` / `getStatusType()` | Записывают и возвращают тип статуса |
| `getStatusPercent()` / `getStatusCounter()` | Возвращают долю выполнения и строку счетчика |
| `isAirDesign()` | Сообщает, включено ли Air Design |
| `getContainer()` / `renderTo(node)` | Возвращают узел и размещают индикатор |
| `destroy()` | Удаляет индикатор и очищает объект |

`rotation: true` вращает кольцо вокруг центра, пока значение не достигнет предельного. Класс снимает анимацию после `update()` с `maxValue` или метода `finish()`.

## Пример

```js
import { ProgressRound } from 'ui.progressround';

const round = new ProgressRound({
    value: 0,
    maxValue: 12,
    width: 120,
    useAirDesign: true,
    statusType: ProgressRound.Status.INCIRCLE,
    textAfter: 'Задачи выполнены',
});

round.renderTo(document.getElementById('progress-container'));
round.update(7);
```

```js
import { ProgressRound } from 'ui.progressround';

const spinner = new ProgressRound({
    value: 0,
    maxValue: 100,
    width: 45,
    lineSize: 3,
    rotation: true,
    color: ProgressRound.Color.SUCCESS,
});

spinner.renderTo(document.getElementById('progress-container'));
spinner.update(40);
```

## Антипаттерны

### ❌ colorBar и colorTrack в Air Design
```js
// ПЛОХО
const round = new ProgressRound({
    useAirDesign: true,
    colorBar: '#ff0000',
    colorTrack: '#eeeeee',
});
```
**Почему плохо:** в режиме Air Design параметры `colorBar` и `colorTrack` не действуют: линию и дорожку красит градиент и перекрывает собственный цвет.
**Как надо:** выбирать оттенок значением `color` из набора `ProgressRound.Color`.

### ❌ Вращение после finish() без обновления
```js
// ПЛОХО
round.finish();
round.setRotation(true);
```
**Почему плохо:** вращение идет, пока значение не достигло предельного; после `finish()` анимация снимается, и повторное включение не даст ожидаемого эффекта.
**Как надо:** включать `rotation` до завершения, а индикатор завершать вызовом `finish()`.

### ❌ Использование кольца после destroy()
```js
// ПЛОХО
round.destroy();
round.update(5);
```
**Почему плохо:** `destroy()` удаляет узел и очищает свойства объекта — после вызова объект использовать нельзя.
**Как надо:** создавать новый экземпляр `ProgressRound`.

## Чек-лист

- [ ] Не передаются ли `colorBar` и `colorTrack` при `useAirDesign: true`?
- [ ] Включается ли `rotation` до вызова `finish()`?
- [ ] Создается ли новый экземпляр после `destroy()`?
- [ ] Учтено ли, что в Air Design толщина линии по умолчанию 8 px?
- [ ] Используется ли `isAirDesign()` там, где код зависит от режима?

## Связанные разделы

- @docs/ui/system/progressround.md — параметры и статусы кольца.
- @docs/ui/system/progress-overview.md — выбор индикатора.
- @docs/ui/system/typography.md — типографика Air Design.
