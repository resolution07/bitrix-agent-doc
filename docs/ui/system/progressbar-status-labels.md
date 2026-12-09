---
title: "Статус и подписи полосы прогресса"
description: "Типы статуса ProgressBar.Status NONE, PERCENT, COUNTER, подписи textBefore и textAfter, обработчик clickAfterCallback и правило задания до renderTo."
ai_summary: "ProgressBar.Status задает статус рядом с полосой: NONE, PERCENT (30%), COUNTER (12 / 40). Тип статуса задают до renderTo(): у размещенной полосы смена на PERCENT ломает update(), а COUNTER выводится без оформления. Подписи textBefore и textAfter тоже задают в конструкторе, иначе setTextBefore() не поместит узел в индикатор."
tags: [bitrix, ui, progress, progressbar, status, javascript]
---

# Статус и подписи полосы прогресса

## Описание

Статус — число рядом с полосой. Его тип задает значение `ProgressBar.Status`. Подписи `textBefore` и `textAfter` класс размещает перед полосой и после нее, а подпись после полосы может работать как ссылка через `clickAfterCallback`.

## Границы

- Покрывает: `ProgressBar.Status` со значениями `NONE`, `PERCENT`, `COUNTER`, подписи `textBefore` и `textAfter`, `clickAfterCallback` и правило задания до `renderTo()`.
- Не покрывает: методы полосы, параметры кольца и его статусы.
- Смежное — `@docs/ui/system/progressbar.md`; методы — `@docs/ui/system/progressbar-methods.md`.

## Как выбрать

- Если нужен процент выполнения — `ProgressBar.Status.PERCENT`.
- Если нужен счетчик вида `12 / 40` — `ProgressBar.Status.COUNTER`.
- Если статус не нужен — `ProgressBar.Status.NONE`.

## Параметры

| Значение | Описание |
| --- | --- |
| `ProgressBar.Status.NONE` | Без статуса. Значение по умолчанию |
| `ProgressBar.Status.PERCENT` | Доля выполнения в процентах, например `30%` |
| `ProgressBar.Status.COUNTER` | Счетчик вида `12 / 40` |

Проценты класс округляет до целого и ограничивает сотней. В счетчике класс округляет оба числа и не показывает текущее значение больше предельного.

- `textBefore` — подпись перед полосой.
- `textAfter` — подпись после полосы.
- `clickAfterCallback` — обработчик клика по подписи `textAfter`.
- `clearTextAfter()` — удаляет подпись после полосы.

Тип статуса задавайте до того, как разместите полосу на странице: в конструкторе или вызовом `setStatusType()` перед `renderTo()`. Разметку статуса класс создает вместе с контейнером индикатора.

Обе подписи задавайте в конструкторе, даже если текст еще не известен. Класс размещает узлы подписей вместе с контейнером индикатора. Если подписи не было при создании, метод `setTextBefore()` или `setTextAfter()` создаст узел, но не поместит его в индикатор.

## Пример

```js
import { ProgressBar } from 'ui.progressbar';

const bar = new ProgressBar({
    maxValue: 40,
    statusType: ProgressBar.Status.PERCENT,
    textBefore: 'Обработка документов',
    textAfter: 'Отменить',
    clickAfterCallback: () => {
        bar.clearTextAfter();
        bar.setTextBefore('Обработка остановлена');
    },
});

bar.renderTo(document.getElementById('progress-container'));
```

## Антипаттерны

### ❌ Смена типа статуса у размещенной полосы
```js
// ПЛОХО
const bar = new ProgressBar({ value: 10, maxValue: 100 });
bar.renderTo(container);
bar.setStatusType(ProgressBar.Status.PERCENT);
bar.update(20); // ошибка
```
**Почему плохо:** разметка статуса создается вместе с контейнером. Смена типа на `PERCENT` у размещенной полосы приводит к ошибке в следующем `update()`, а смена на `COUNTER` выводит счетчик без оформления.
**Как надо:** задавать `statusType` в конструкторе или через `setStatusType()` до `renderTo()`.

### ❌ setTextBefore() без подписи в конструкторе
```js
// ПЛОХО
const bar = new ProgressBar({ value: 10, maxValue: 100 });
bar.renderTo(container);
bar.setTextBefore('Обработка');
```
**Почему плохо:** узел подписи создается при сборке контейнера; метод создаст новый узел, но не поместит его в индикатор — текст не появится.
**Как надо:** передавать `textBefore` (и `textAfter`) в конструктор, даже пустым, и менять текст сеттером.

## Чек-лист

- [ ] Задан ли `statusType` в конструкторе или до `renderTo()`?
- [ ] Переданы ли `textBefore` и `textAfter` в конструкторе, даже пустыми?
- [ ] Не вызывается ли `setStatusType()` у размещенной полосы?
- [ ] Задан ли `clickAfterCallback`, если подпись работает как ссылка?
- [ ] Обработан ли случай `maxValue = 0` в `getStatusPercent()`?

## Связанные разделы

- @docs/ui/system/progressbar.md — параметры и оформление полосы.
- @docs/ui/system/progressbar-methods.md — методы и бесконечная загрузка.
- @docs/ui/system/progressround.md — статусы кольца.
