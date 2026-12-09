---
title: "Подписка на команду и маршрутизация"
description: "BX.PULL.subscribe для одной и нескольких команд, аргументы callback, тип подписки и класс с методами-обработчиками."
ai_summary: "Подписка принимает moduleId, command, callback и type. Для одной команды callback получает params, extra, command; без command — объект data. Класс использует getModuleId и getMap либо методы handle<Command>."
tags: [bitrix, pull, javascript, subscribe, callbacks, routing]
---

# Подписка на команду и маршрутизация

## Описание

Начните с обработчика одной команды. Если нужно принимать несколько команд модуля, используйте общий обработчик или разнесите команды по методам класса. Выберите один вариант: если подключить все примеры одновременно, одну команду будут обрабатывать несколько функций.

Для регистрации обработчика передайте в `BX.PULL.subscribe` объект:

- `moduleId` — строка, соответствующая серверному `module_id`;
- `command` — строка с именем команды;
- `callback` — функция обработки;
- `type` — тип подписки, по умолчанию `BX.PullClient.SubscriptionType.Server`.

Для серверных команд `type` можно не задавать. Типы `Client` и `Online` не заменяют серверную подписку.

При подписке на одну команду обработчик принимает `params`, `extra`, `command`. Данные находятся непосредственно в `params`, `extra` содержит служебные сведения о доставке, `command` — имя команды. Четвертым аргументом клиент передает объект `{type, moduleId}`. Не используйте служебное время из `extra` как версию отчета.

Если опустить `command`, обработчик получит объект `data` с полями `command`, `params`, `extra`, а вторым аргументом — `{type, moduleId}`.

Класс с обработчиками указывает модуль в `getModuleId()`, а соответствие команд и функций — в `getMap()`. Вызов `bind(this)` сохраняет доступ к полям экземпляра. Без `getMap()` клиент ищет метод `handleReportReady(params, extra, command)`. Если `getSubscriptionType()` не задан, используется тип `Server`.

## Границы

- Покрывает: `BX.PULL.subscribe` — `moduleId`, `command`, `callback`, `type`, аргументы обработчика и маршрутизацию через класс.
- Не покрывает: снятие подписок, версии состояния и восстановление после разрыва.
- Снятие обработчиков — `@docs/modules/pull/javascript-client/handler-lifecycle.md`; версии — `@docs/modules/pull/javascript-client/state-and-reconnect.md`.

## Как выбрать

- Нужна одна команда — подписка с `command` и обработчиком `(params, extra, command)`.
- Нужны несколько команд модуля — общий обработчик с объектом `data`.
- Команд много и нужны отдельные методы — класс с `getModuleId()` и `getMap()`.

## Параметры

- `moduleId` — идентификатор модуля.
- `command` — имя команды; можно опустить.
- `callback` — функция или метод.
- `type` — `Server`, `Client`, `Online` или `Status`.
- Возврат `subscribe` — функция отписки.

## Пример

```html
<p id="report-status" aria-live="polite">Ожидание команды для отчета 42.</p>
<button id="report-stop" type="button">Прекратить обработку</button>

<script>
BX.ready(function () {
    const output = document.getElementById('report-status');
    const stopButton = document.getElementById('report-stop');

    if (!BX.PULL || typeof BX.PULL.subscribe !== 'function')
    {
        output.textContent = 'Клиент Push and Pull недоступен.';
        stopButton.disabled = true;
        return;
    }

    const unsubscribe = BX.PULL.subscribe({
        moduleId: 'example.reports',
        command: 'reportReady',
        callback: function (params, extra, command) {
            if (!params || params.reportId !== 42 || typeof params.text !== 'string')
            {
                return;
            }

            output.textContent = params.text;
        }
    });

    stopButton.addEventListener('click', function () {
        unsubscribe();
        stopButton.disabled = true;
        output.textContent = 'Обработка команд прекращена.';
    }, { once: true });
});
</script>
```

```js
const unsubscribe = BX.PULL.subscribe({
    moduleId: 'example.reports',
    callback: function (data) {
        if (!data.params || data.params.reportId !== 42)
        {
            return;
        }

        switch (data.command)
        {
            case 'reportReady':
                console.log('Отчет готов', data.params);
                break;
            case 'reportFailed':
                console.log('Ошибка формирования отчета', data.params);
                break;
        }
    }
});
```

```js
class ReportCommands
{
    constructor(reportId, onChange)
    {
        this.reportId = reportId;
        this.onChange = onChange;
    }

    getModuleId()
    {
        return 'example.reports';
    }

    getMap()
    {
        return {
            reportReady: this.handleChange.bind(this),
            reportFailed: this.handleChange.bind(this)
        };
    }

    handleChange(params, extra, command)
    {
        if (params && params.reportId === this.reportId)
        {
            this.onChange(params, extra, command);
        }
    }
}

const unsubscribe = BX.PULL.subscribe(new ReportCommands(42, function (params) {
    console.log('Состояние отчета изменилось', params);
}));
```

## Антипаттерны

### ❌ Несколько обработчиков одной команды
```js
// ПЛОХО: команда обработается дважды
BX.PULL.subscribe({moduleId: 'example.reports', command: 'reportReady', callback: render});
BX.PULL.subscribe({moduleId: 'example.reports', command: 'reportReady', callback: log});
```
**Почему плохо:** каждый обработчик изменит интерфейс или запустит запрос, и побочные эффекты удвоятся.
**Как надо:** использовать один обработчик и внутри него вызывать нужные функции.

### ❌ Ожидание `params` в общем обработчике
```js
// ПЛОХО: без command callback получает объект data
BX.PULL.subscribe({
    moduleId: 'example.reports',
    callback: function (params) {
        console.log(params.reportId);
    }
});
```
**Почему плохо:** форма аргументов зависит от формы подписки; `params.reportId` окажется `undefined`.
**Как надо:** читать `data.params` в общем обработчике.

### ❌ Использование `extra` как версии объекта
**Почему плохо:** это служебное время доставки, а не версия данных приложения.
**Как надо:** передавать собственное поле версии в `params`.

## Чек-лист

- [ ] Для одной команды задан `command`, и обработчик читает `params` напрямую?
- [ ] В общем обработчике данные читаются из `data.params`?
- [ ] `moduleId` совпадает с серверным `module_id`?
- [ ] На одну команду зарегистрирован один обработчик?
- [ ] Тип `Server` не заменен на `Client` или `Online`?
- [ ] Версия объекта передается в `params`, а не берется из `extra`?

## Связанные разделы

- @docs/modules/pull/javascript-client/handler-lifecycle.md — снятие обработчиков.
- @docs/modules/pull/javascript-client/state-and-reconnect.md — версии и восстановление.
