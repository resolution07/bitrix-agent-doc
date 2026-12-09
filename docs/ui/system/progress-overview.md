---
title: "Индикаторы прогресса: обзор"
description: "Расширения ui.progressbar и ui.progressround: выбор полосы или кольца, подключение, глобальные имена и ограничения по ARIA и событиям."
ai_summary: "ui.progressbar дает класс ProgressBar для горизонтальной полосы, ui.progressround — ProgressRound для кольца. Оба принимают value и maxValue, размещаются renderTo() и обновляются update(). Серверного API нет. Классы не добавляют ARIA-атрибуты и не отправляют события. BX.UI.Progressround устарел."
tags: [bitrix, ui, progress, javascript, ui-progressbar]
---

# Индикаторы прогресса: обзор

## Описание

`ui.progressbar` и `ui.progressround` — расширения Bitrix Framework для индикаторов прогресса. Индикатор показывает, какая часть длительной операции выполнена: сколько документов обработано, сколько файлов загружено, сколько шагов пройдено.

Каждое расширение дает свой JavaScript-класс: `ProgressBar` из `ui.progressbar` — для горизонтальной полосы, `ProgressRound` из `ui.progressround` — для кольца. Серверного API у расширений нет: отрисовать индикатор на стороне PHP нельзя.

Оба класса работают по одной схеме: задайте текущее значение `value` и предельное `maxValue`, разместите индикатор на странице и после каждого шага операции передавайте новое значение в метод `update()`.

## Границы

- Покрывает: выбор между `ui.progressbar` и `ui.progressround`, подключение, глобальные имена, `value` и `maxValue`, отсутствие ARIA и серверного API.
- Не покрывает: параметры и методы полосы, параметры и методы кольца, Air Design.
- Смежное — `@docs/ui/system/progressbar.md`; кольцо — `@docs/ui/system/progressround.md`.

## Как выбрать

- Если нужна горизонтальная полоса — `ProgressBar` из `ui.progressbar`.
- Если нужно кольцо или оформление Air Design — `ProgressRound` из `ui.progressround`.
- Если нужна подпись-ссылка после индикатора — `ProgressBar`.
- Если нужен статус внутри кольца — `ProgressRound` со статусом `INCIRCLE`.

## Параметры

| Что сравниваем | `ui.progressbar` | `ui.progressround` |
| --- | --- | --- |
| Форма | Горизонтальная полоса | Кольцо |
| Размер | Толщина полосы: два готовых значения или число пикселей | Диаметр кольца и толщина линии в пикселях |
| Место статуса | Только рядом с полосой | Рядом с кольцом или внутри него |
| Подпись как ссылка | Есть: подпись после полосы принимает обработчик клика | Нет |
| Вертикальная раскладка | Есть: подписи и статус встают над полосой и под ней | Всегда вертикальная |
| Состояние без известного объема работы | Бесконечное движение полосы | Вращение кольца |
| Оформление Air Design | Нет | Есть |

Полоса занимает всю ширину родительского блока. Контейнер кольца тоже занимает всю ширину, но само кольцо остается квадратом заданного диаметра и выравнивается по центру.

Если данные еще не пришли и нужно занять место под будущее содержимое, используйте скелетон загрузки. Оба индикатора требуют числовых значений.

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.progressbar');
```

```js
import { ProgressBar } from 'ui.progressbar';
import { ProgressRound, ProgressRoundColor, ProgressRoundStatus } from 'ui.progressround';
```

`ui.progressbar` экспортирует только класс `ProgressBar`; наборы значений доступны как свойства класса: `ProgressBar.Color`, `ProgressBar.Size`, `ProgressBar.Status`.

`ui.progressround` экспортирует и класс, и наборы значений: `ProgressRound.Color` или `ProgressRoundColor`, `ProgressRound.Status` или `ProgressRoundStatus`.

После загрузки расширений те же имена доступны глобально: `BX.UI.ProgressBar`, `BX.UI.ProgressRound`, `BX.UI.ProgressRoundColor` и `BX.UI.ProgressRoundStatus`.

## Антипаттерны

### ❌ Устаревшее BX.UI.Progressround
```js
// ПЛОХО
const round = new BX.UI.Progressround({ value: 0 });
```
**Почему плохо:** свойство `BX.UI.Progressround` устарело: оно ссылается на тот же класс и работает, но в новом коде закрепляет устаревшее имя.
**Как надо:** использовать `BX.UI.ProgressRound` или импорт из `ui.progressround`.

### ❌ Индикатор без ARIA для скринридера
```js
// ПЛОХО
const bar = new ProgressBar({ value: 10, maxValue: 100 });
bar.renderTo(container);
```
**Почему плохо:** ни один класс не добавляет ARIA-атрибуты: индикатор собран из обычных блоков и не сообщает скринридеру ни роль, ни текущее значение.
**Как надо:** получить узел через `getContainer()` и задать `role="progressbar"`, `aria-valuenow`, `aria-valuemin` и `aria-valuemax` самостоятельно.

## Исключения и legacy

- `BX.UI.Progressround` устарел: ссылается на тот же класс, но в новом коде используют `BX.UI.ProgressRound` или импорт из `ui.progressround`.

## Чек-лист

- [ ] Выбран ли класс под форму индикатора: полоса или кольцо?
- [ ] Добавлены ли `role="progressbar"` и `aria-value*` вручную?
- [ ] Передается ли новое значение в `update()` после каждого шага операции?
- [ ] Не используется ли `BX.UI.Progressround` в новом коде?
- [ ] Не рассчитывает ли код на серверный рендер индикатора?

## Связанные разделы

- @docs/ui/system/progressbar.md — параметры и оформление полосы.
- @docs/ui/system/progressbar-status-labels.md — подписи, статусы и методы полосы.
- @docs/ui/system/progressround.md — кольцо, размеры и цвета.
- @docs/ui/system/progressround-air.md — Air Design, вращение и завершение.
