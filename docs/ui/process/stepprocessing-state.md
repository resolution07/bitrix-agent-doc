---
title: "Состояния, обработчики и события процесса"
description: "Состояния ProcessState, обработчики StateChanged, StepCompleted, RequestStart, RequestStop, RequestFinalize, события и показ ошибок."
ai_summary: "getState() возвращает состояния INTERMEDIATE, RUNNING, CANCELING, STOPPED, COMPLETED, ERROR. ProcessResultStatus содержит progress и completed для поля STATUS. Обработчики: StateChanged, StepCompleted, RequestStart, RequestStop, RequestFinalize; RequestStop и RequestFinalize заменяют штатные запросы. События идут через EventEmitter."
tags: [bitrix, ui, stepprocessing, javascript, state, events]
---

# Состояния, обработчики и события процесса

## Описание

Расширение сообщает о ходе процесса двумя способами: обработчиками и событиями. Состояние возвращает метод `getState()`, значения перечислены в объекте `ProcessState`.

## Границы

- Покрывает: `getState()`, состояния `ProcessState`, `ProcessResultStatus`, обработчики `StateChanged`, `StepCompleted`, `RequestStart`, `RequestStop`, `RequestFinalize` и события `EventEmitter`.
- Не покрывает: очередь шагов и параметры процесса, подписи диалога.
- Смежное — `@docs/ui/process/stepprocessing-queue.md`; `@docs/ui/process/stepprocessing-messages.md`.

## Как выбрать

- Нужно реагировать на смену состояния — задайте обработчик `StateChanged`.
- Нужно дополнить запрос шага — используйте `RequestStart` с объектом `FormData`.
- Нужен свой запрос отмены — `RequestStop`, но штатный `cancel` тогда не вызовется.

## Параметры

| Состояние | Значение | Когда наступает |
| --- | --- | --- |
| `intermediate` | `INTERMEDIATE` | Диалог открыт, процесс не запущен; доступна кнопка запуска |
| `running` | `RUNNING` | Идет запрос шага; доступна остановка, кнопка закрытия скрыта |
| `canceling` | `CANCELING` | Нажата кнопка остановки, отправлен запрос отмены |
| `stopped` | `STOPPED` | Операция остановлена: во время отмены пришел ответ `PROGRESS` |
| `completed` | `COMPLETED` | Процесс закончен |
| `error` | `ERROR` | Запрос вернул ошибку; индикатор краснеет |

`ProcessResultStatus` содержит только `progress` (`PROGRESS`) и `completed` (`COMPLETED`) — значения поля `STATUS` в ответе контроллера. Ошибку контроллер сообщает списком ошибок ответа.

Обработчики (`ProcessCallback`) задают параметром `handlers` или методом `setHandler(type, handler)`:

| Обработчик | Когда вызывается и что получает |
| --- | --- |
| `StateChanged` | При каждой смене состояния: новое состояние и результат последнего ответа |
| `StepCompleted` | После каждого успешного ответа: `STATUS` и весь ответ. Только в обработчиках шага |
| `RequestStart` | Перед запросом шага: объект `FormData`, куда можно дописать поля |
| `RequestStop` | Вместо запроса отмены: копия параметров процесса |
| `RequestFinalize` | Вместо запроса завершения: копия параметров процесса |

Внутри обработчика `this` — объект `Process`. Обработчик шага перекрывает обработчик процесса с тем же именем. Обработчики `dialogShown` и `dialogClosed` задают до первого открытия диалога.

События идут через `EventEmitter`: `ProcessEvent.StateChanged` (`BX.UI.StepProcessing.StateChanged`), `ProcessEvent.BeforeRequest`, `DialogEvent.Shown`, `Closed`, `Start`, `Stop`. У `BeforeRequest` данные — поля `process` и `actionData`; у запроса шага это `FormData`, у отмены и завершения — обычный объект.

Ошибки расширение показывает само: красная плашка над индикатором, состояние `ERROR`, кнопка закрытия доступна. Показываются последние десять ошибок. Ответ `401` выводится текстом `AuthError` без повтора; `NETWORK_ERROR` повторяется дважды с паузой пятнадцать секунд.

## Пример

```js
import { ProcessManager, ProcessCallback, ProcessState } from 'ui.stepprocessing';

ProcessManager.create({
    id: 'documentExport',
    controller: 'my:content.DocumentExport',
    queue: [{ action: 'export' }],
}).setHandler(ProcessCallback.StateChanged, function(state) {
    if (state === ProcessState.completed) {
        this.closeDialog();
    }
});
```

```js
import { EventEmitter } from 'main.core.events';
import { ProcessEvent } from 'ui.stepprocessing';

EventEmitter.subscribe(ProcessEvent.BeforeRequest, (event) => {
    const { process, actionData } = event.getData();

    if (process.getId() !== 'documentExport') {
        return;
    }

    if (actionData instanceof FormData) {
        actionData.append('sourcePage', location.pathname);
    } else {
        actionData.sourcePage = location.pathname;
    }
});
```

## Антипаттерны

### ❌ Сравнение StateChanged с ProcessResultStatus
```js
// ПЛОХО: объекты разные
if (state === ProcessResultStatus.completed) { ... }
```
**Почему плохо:** `ProcessState` описывает состояние процесса, а `ProcessResultStatus` — значение `STATUS` в ответе контроллера; совпадает только строка значения.
**Как надо:** в `StateChanged` сравнивать с `ProcessState`, в `StepCompleted` — с `ProcessResultStatus`.

### ❌ RequestStop без очистки состояния на сервере
```js
// ПЛОХО: действие cancel не вызовется
process.setHandler(ProcessCallback.RequestStop, () => { /* ... */ });
```
**Почему плохо:** `RequestStop` заменяет штатный запрос, а не дополняет его: расширение не вызовет действие `cancel`.
**Как надо:** выполнять очистку состояния и временных файлов из обработчика самостоятельно.

### ❌ BeforeRequest без проверки типа actionData
```js
// ПЛОХО: упадет на первой отмене
actionData.append('sourcePage', location.pathname);
```
**Почему плохо:** у запроса шага `actionData` — `FormData`, а у запросов отмены и завершения — обычный объект.
**Как надо:** проверять `actionData instanceof FormData` и работать соответственно.

## Чек-лист

- [ ] В `StateChanged` состояние сравнивается с `ProcessState`?
- [ ] В `StepCompleted` статус сравнивается с `ProcessResultStatus`?
- [ ] При замене `RequestStop` очистка состояния выполнена вручную?
- [ ] `actionData` проверяется на `instanceof FormData`?
- [ ] Обработчик шага не дублирует обработчик процесса с тем же именем?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-queue.md — шаги и ответы контроллера.
- @docs/ui/process/stepprocessing-messages.md — подписи и тексты диалога.
