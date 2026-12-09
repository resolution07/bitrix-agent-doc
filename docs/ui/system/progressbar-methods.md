---
title: "Методы ProgressBar и бесконечная загрузка"
description: "Методы ProgressBar: update, setValue, finish, setColor, setSize, clearTextAfter, destroy, а также режим infiniteLoading для работы неизвестного объема."
ai_summary: "update(value) ограничивает значение предельным и перерисовывает полосу, setValue() только записывает, finish() заполняет полосу целиком, isFinish() проверяет завершение. setSize() числом стирает colorBar и colorTrack. infiniteLoading двигает полосу по дорожке, но при value 0 движения не видно."
tags: [bitrix, ui, progress, progressbar, methods, javascript]
---

# Методы ProgressBar и бесконечная загрузка

## Описание

Методы класса `ProgressBar` меняют значение и оформление уже созданной полосы. Режим `infiniteLoading` показывает работу, объем которой еще неизвестен.

## Границы

- Покрывает: методы `ProgressBar` — `update`, `setValue`, `finish`, `isFinish`, `setColor`, `setSize`, `getStatusPercent`, `destroy`, режим `infiniteLoading`.
- Не покрывает: параметры конструктора, типы статуса и подписи, круговой индикатор.
- Смежное — `@docs/ui/system/progressbar.md`; статусы — `@docs/ui/system/progressbar-status-labels.md`.

## Как выбрать

- Если известна доля выполнения — обычный режим с `value` и `maxValue`.
- Если объем работы неизвестен — `infiniteLoading: true` с ненулевым `value`.
- Если операция завершена — `finish()`, а не `update()` с вычисленным значением.

## Параметры

| Метод | Описание |
| --- | --- |
| `update(value)` | Записывает значение, ограничивает его предельным и перерисовывает полосу |
| `setValue(value)` | Записывает значение и ограничивает его предельным. Полосу не перерисовывает |
| `getValue()` | Возвращает текущее значение |
| `setMaxValue(value)` / `getMaxValue()` | Меняют и возвращают предельное значение |
| `finish()` | Заполняет полосу целиком: вызывает `update()` с предельным значением |
| `isFinish()` | Сообщает, достигло ли значение предельного |
| `setColor(color)` | Меняет цвет на значение из `ProgressBar.Color` |
| `setColorBar(color)` / `setColorTrack(color)` | Задают собственный цвет полосы или дорожки и снимают цвет из набора |
| `setSize(size)` | Меняет толщину: значение из набора или число пикселей. Число стирает цвета `colorBar` и `colorTrack` |
| `setFill(fill)` / `setColumn(column)` | Включают подложку и вертикальную раскладку |
| `setTextBefore(text)` / `setTextAfter(text)` | Меняют подписи, если они заданы в конструкторе |
| `clearTextAfter()` | Удаляет подпись после полосы |
| `setClickAfterCallback(callback)` | Меняет обработчик клика по подписи |
| `setStatusType(type)` / `getStatusType()` | Записывают и возвращают тип статуса; разметку у размещенной полосы не меняют |
| `getStatusPercent()` | Возвращает долю выполнения: целое от 0 до 100 или строку `0%` при `maxValue = 0` |
| `getStatusCounter()` | Возвращает строку счетчика вида `12 / 40` |
| `getContainer()` / `renderTo(node)` | Возвращают узел и размещают индикатор |
| `destroy()` | Удаляет индикатор и очищает объект |

`infiniteLoading: true` включает бесконечное движение полосы по дорожке. Ширину бегущей полосы класс считает по `value` и `maxValue`: при `value: 30` и `maxValue: 100` по дорожке ездит полоса шириной 30 % дорожки.

## Пример

```js
bar.update(bar.getValue() + 1);
```

```js
import { ProgressBar } from 'ui.progressbar';

const bar = new ProgressBar({
    value: 30,
    maxValue: 100,
    size: ProgressBar.Size.LARGE,
    infiniteLoading: true,
    textBefore: 'Подготовка списка',
});

bar.renderTo(document.getElementById('progress-container'));
```

## Антипаттерны

### ❌ infiniteLoading с value 0
```js
// ПЛОХО
const bar = new ProgressBar({ value: 0, maxValue: 100, infiniteLoading: true });
```
**Почему плохо:** ширина бегущей полосы считается по `value` и `maxValue`; при нулевом значении ширина равна нулю и движения не видно.
**Как надо:** задавать ненулевое `value`, например `30`, и оставлять статус `NONE`: долю выполнения такой индикатор не показывает.

### ❌ setSize числом после своих цветов
```js
// ПЛОХО
bar.setColorBar('#00a2e8');
bar.setSize(4);
```
**Почему плохо:** `setSize()` с числом стирает собственные цвета, заданные через `colorBar` и `colorTrack` — полоса вернется к цвету из набора.
**Как надо:** задавать размер до собственных цветов или повторно вызывать `setColorBar()` и `setColorTrack()` после смены размера.

### ❌ Использование полосы после destroy()
```js
// ПЛОХО
bar.destroy();
bar.update(10);
```
**Почему плохо:** `destroy()` удаляет узел и очищает свойства объекта, после вызова объект непригоден.
**Как надо:** создавать новый экземпляр `ProgressBar`.

## Чек-лист

- [ ] Задается ли `value` больше нуля при `infiniteLoading`?
- [ ] Задаются ли свои цвета после `setSize()` с числом?
- [ ] Используется ли `finish()` для завершения полосы?
- [ ] Создается ли новый экземпляр после `destroy()`?
- [ ] Учтено ли, что `setSize()` числом снимает `colorBar` и `colorTrack`?

## Связанные разделы

- @docs/ui/system/progressbar.md — параметры полосы.
- @docs/ui/system/progressbar-status-labels.md — статусы и подписи.
- @docs/ui/system/progressround.md — круговой индикатор.
