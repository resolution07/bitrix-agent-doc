---
title: "Параметры процесса ui.stepprocessing"
description: "Параметры create() в ui.stepprocessing: id, controller, component, params, queue, optionsFields, messages, кнопки, размеры диалога и popupOptions."
ai_summary: "create() принимает id, controller или component, componentMode, params, queue, optionsFields, messages, handlers, showButtons, dialogMinWidth, dialogMaxWidth, popupOptions. Методы процесса: showDialog, closeDialog, start, stop, getState, setParam, getParam, setParams, addQueueAction, setQueue, setHandler, setMessage, getDialog, callAction."
tags: [bitrix, ui, stepprocessing, javascript, parameters, dialog]
---

# Параметры процесса ui.stepprocessing

## Описание

Первый и единственный аргумент метода `create()` — параметры процесса. Каждый метод процесса возвращает сам процесс, поэтому настройку собирают цепочкой.

## Границы

- Покрывает: параметры `create()` — `id`, `controller`, `component`, `params`, `queue`, `optionsFields`, `messages`, `showButtons`, размеры диалога, `popupOptions` и методы процесса.
- Не покрывает: устройство очереди и ответы контроллера, поля запуска.
- Смежное — `@docs/ui/process/stepprocessing-queue.md`; `@docs/ui/process/stepprocessing-fields.md`.

## Как выбрать

- Параметры одинаковы для всех шагов — задайте их в `params`.
- Значения выбирает пользователь — опишите поля в `optionsFields`.
- Нужно изменить оформление окна — используйте `popupOptions`.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | Идентификатор процесса для `get()`. Без него создается случайный идентификатор, и найти процесс нельзя |
| `controller` | `string` | Контроллер, к действиям которого идут запросы. Имя как в `BX.ajax.runAction()`, без действия |
| `component` | `string` | Компонент вместо контроллера; учитывается, только если `controller` не задан |
| `componentMode` | `string` | Режим вызова действия компонента: `class` (по умолчанию) или `ajax` |
| `params` | `Object` | Поля, которые уходят в каждый запрос. Вложенные массивы раскладываются в `имя[ключ]` |
| `queue` | `Array` | Очередь шагов процесса |
| `optionsFields` | `Object` \| `Array` | Поля, которые пользователь заполняет до запуска |
| `messages` | `Object` | Подписи диалога и служебные тексты |
| `handlers` | `Object` | Обработчики процесса |
| `showButtons` | `Object` | Какие кнопки создать: `start`, `stop`, `close`. По умолчанию все три |
| `dialogMinWidth` | `number` | Минимальная ширина окна, по умолчанию `500` |
| `dialogMaxWidth` | `number` | Максимальная ширина окна, по умолчанию `1000` |
| `popupOptions` | `Object` | Параметры всплывающего окна, накладываются поверх настроек расширения |

Кнопку, отключенную параметром `showButtons`, расширение не создает вовсе: кнопка остановки не появится даже во время работы процесса.

Окно создается перетаскиваемым и изменяемым по размеру, с затемнением фона; закрыть его щелчком мимо окна или клавишей Esc нельзя. Эти настройки меняет `popupOptions`.

Методы процесса: `showDialog()`, `closeDialog()`, `start(step)`, `stop()`, `getState()`, `getId()`, `setParam(name, value)`, `getParam(name)`, `setParams(params)` (заменяет весь набор), `addQueueAction(step)`, `setQueue(steps)` (добавляет в конец, прежние не удаляет), `setHandler(type, handler)`, `setHandlers(handlers)`, `setMessage(id, text)`, `setMessages(messages)`, `getDialog()`, `callAction(name)`.

Подписи расширение копирует в диалог при его создании, поэтому `setMessage()` и `setMessages()` меняют окно только до первого `showDialog()`.

## Пример

```js
ProcessManager.create({
    id: 'documentExport',
    controller: 'my:content.DocumentExport',
    dialogMaxWidth: 600,
    popupOptions: {
        resizable: false,
        draggable: false,
        disableScroll: true,
    },
    queue: [{ action: 'export' }],
});
```

```js
ProcessManager.get('documentExport')
    .setParams(BX.ajax.prepareForm(document.getElementById('document-filter')).data)
    .showDialog()
    .start();
```

## Антипаттерны

### ❌ setParams() после start()
```js
// ПЛОХО: параметры не попадут в текущий запуск
process.showDialog().start().setParams(formData);
```
**Почему плохо:** `setParams()` заменяет весь набор полей запроса, а токен процесса расширение кладет в параметры уже при запуске; вызывать метод нужно до `start()`.
**Как надо:** `setParams(formData).showDialog().start()`.

### ❌ Расчет на параметр method
```js
// ПЛОХО: запрос все равно уйдет POST
ProcessManager.create({ method: 'GET', controller: 'my:content.Export', queue });
```
**Почему плохо:** расширение объявляет параметр `method`, но не применяет его: запросы шагов, отмены и завершения всегда уходят методом `POST`.
**Как надо:** рассчитывать серверную часть на `POST`.

### ❌ Отключение кнопки остановки для долгой операции
```js
// ПЛОХО: пользователь не сможет прервать выгрузку
showButtons: { stop: false }
```
**Почему плохо:** кнопка не создается вовсе и не появится даже во время работы процесса.
**Как надо:** оставлять кнопку остановки для операций, которые пользователю может понадобиться прервать.

## Чек-лист

- [ ] У процесса задан `id`, чтобы его можно было найти через `get()`?
- [ ] `setParams()` вызывается до `start()`?
- [ ] Серверная часть рассчитывает на `POST`?
- [ ] Для прерываемой операции оставлена кнопка остановки?
- [ ] `popupOptions` не ломает обязательные настройки расширения?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-queue.md — шаги и серверная часть.
- @docs/ui/process/stepprocessing-fields.md — поля параметров запуска.
