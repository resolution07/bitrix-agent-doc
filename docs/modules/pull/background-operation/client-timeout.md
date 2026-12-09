---
title: "Клиентское ожидание и завершение наблюдения"
description: "Файл operation-view.js: запуск операции, ограничение ожидания, финальное чтение и обработка отказа в доступе."
ai_summary: "mountReportOperation объединяет mountReportView с кнопками и тайм-аутом. launch хранит версию запуска и сбрасывается до ответа, generation отсекает поздние ответы. finalRead завершает наблюдение через 60 секунд и читает результат."
tags: [bitrix, pull, background, javascript, timeout, generation]
---

# Клиентское ожидание и завершение наблюдения

## Описание

Файл `/local/pull-demo/operation-view.js` использует `mountReportView`, которая отвечает за обработчики Pull, повторное чтение и восстановление связи. Новый файл управляет кнопками и временем ожидания.

| Функция | Назначение | Когда вызывается |
|---|---|---|
| `api` | Отправляет HTTP-запрос и проверяет ответ | При чтении, подписке и запуске |
| `open` | Создает наблюдение с новым сроком ожидания | При открытии и нажатии кнопок |
| `readReport` | Подготавливает наблюдение, при необходимости запускает операцию, затем читает состояние | Из `mountReportView` |
| `stop` | Снимает обработчики, отменяет запрос и останавливает таймер | При закрытии или завершении |
| `finalRead` | Один раз проверяет результат после ожидания | Через 60 секунд |
| `apply` | Показывает сохраненное состояние и доступность запуска | После завершающего чтения |

Первый вызов `readReport` выполняет `observe`, а после нажатия кнопки запуска — еще и `start`. К этому моменту `mountReportView` уже зарегистрировала JS-обработчики; обычные повторные вызовы только читают состояние.

Переменная `launch` хранит версию, с которой пользователь нажал кнопку. Код сбрасывает ее до ожидания ответа: при сетевой ошибке неизвестно, сохранил ли сервер задание, поэтому следующий вызов проверяет результат, не повторяя запуск. Серверная проверка версии защищает от повторной отправки того же POST.

Счетчик `generation` обозначает очередное открытие интерфейса: ответ предыдущего открытия игнорируется. Отложенный вызов с нулевой задержкой дает `mountReportView` завершить обработку данных перед снятием подписок.

## Границы

- Покрывает: `/local/pull-demo/operation-view.js` — `mountReportOperation`, `open`, `finalRead`, `stop`, `apply`, тайм-аут 60 секунд и отсечение поздних ответов по `generation`.
- Не покрывает: базовую функцию наблюдения `mountReportView`, контракт HTTP API и серверное хранение состояния.
- Базовая функция наблюдения — `@docs/modules/pull/javascript-client/report-view.md`; контракт API — `@docs/modules/pull/background-operation/operation-api.md`.

## Параметры

- `deadline` — таймер завершения ожидания.
- `generation` — номер открытия интерфейса.
- `launch` — версия для запуска или `null`.
- `revision` — последняя примененная версия.
- `finalRead` — одно чтение после ожидания.

## Пример

```js
function mountReportOperation(root)
{
    const output = root.querySelector('[data-role="output"]');
    const status = root.querySelector('[data-role="status"]');
    const launchResult = root.querySelector('[data-role="launch"]');
    const startButton = root.querySelector('[data-role="start"]');
    const openButton = root.querySelector('[data-role="open"]');
    const closeButton = root.querySelector('[data-role="close"]');
    const url = '/local/pull-demo/operation.php?reportId=42';
    let destroyView = null;
    let deadline = null;
    let request = null;
    let generation = 0;
    let revision = null;
    let disposed = false;

    async function api(action, signal, extra = {})
    {
        const options = { credentials: 'same-origin', cache: 'no-store', signal };
        if (action)
        {
            options.method = 'POST';
            options.body = new URLSearchParams({
                action, sessid: BX.bitrix_sessid(), ...extra
            });
        }
        const response = await fetch(url, options);
        const data = await response.json();
        if (!response.ok)
        {
            const error = new Error(data.error || 'Не удалось прочитать состояние.');
            error.status = response.status;
            throw error;
        }
        // Отсекаем неожиданный ответ до передачи данных в интерфейс
        if (data.reportId !== 42 || !Number.isSafeInteger(data.revision)
            || data.revision < 0 || typeof data.text !== 'string'
            || typeof data.canStart !== 'boolean'
            || !['idle', 'queued', 'ready', 'failed'].includes(data.status)
            || (action === 'start' && typeof data.started !== 'boolean'))
        {
            throw new Error('Некорректное состояние отчета.');
        }
        return data;
    }

    function stop()
    {
        // Увеличиваем поколение, чтобы поздние ответы не изменили закрытый интерфейс
        generation += 1;
        clearTimeout(deadline);
        if (destroyView)
        {
            // mountReportView освобождает обработчик команд Pull
            destroyView();
            destroyView = null;
        }
        if (request)
        {
            request.abort();
            request = null;
        }
        startButton.disabled = true;
    }

    function apply(data)
    {
        revision = data.revision;
        output.textContent = data.text;
        startButton.disabled = !data.canStart || data.status === 'queued';
    }

    // Одно чтение после окончания ожидания, без повторного запуска операции
    async function finalRead()
    {
        // Останавливаем наблюдение, затем однократно читаем сохраненный итог
        stop();
        const current = generation;
        const controller = new AbortController();
        request = controller;
        const timeout = setTimeout(() => controller.abort(), 10000);
        try
        {
            const data = await api(null, controller.signal);
            if (disposed || current !== generation) { return; }
            apply(data);
            status.textContent = data.status === 'queued'
                ? 'Ожидание завершено. Расчет еще не подтвержден. Нажмите «Проверить состояние».'
                : 'Состояние проверено. Наблюдение завершено.';
        }
        catch (error)
        {
            if (disposed || current !== generation) { return; }
            output.textContent = '';
            status.textContent = 'Не удалось проверить результат. Нажмите «Проверить состояние».';
        }
        finally
        {
            clearTimeout(timeout);
            if (request === controller) { request = null; }
        }
    }

    function open(launchRevision = null)
    {
        if (disposed) { return; }
        stop();
        output.textContent = '';
        status.textContent = 'Проверка состояния...';
        const current = generation;
        let firstRead = true;
        let launch = launchRevision;
        if (launch !== null)
        {
            launchResult.textContent = 'Подготовка запуска...';
        }
        deadline = setTimeout(finalRead, 60000);

        // mountReportView сначала регистрирует обработчики, затем вызывает readReport
        destroyView = mountReportView({
            reportId: 42,
            output,
            status,
            readReport: async function (reportId, signal) {
                try
                {
                    if (firstRead)
                    {
                        // На первом чтении подтверждаем серверное наблюдение
                        await api('observe', signal);
                        firstRead = false;
                    }
                    if (disposed || current !== generation || signal.aborted)
                    {
                        throw new Error('Наблюдение закрыто.');
                    }
                    if (launch !== null)
                    {
                        const expectedRevision = launch;
                        // При потере ответа следующие запросы только читают состояние
                        launch = null;
                        try
                        {
                            const result = await api('start', signal, { revision: String(expectedRevision) });
                            if (disposed || current !== generation) { return result; }
                            launchResult.textContent = result.started
                                ? 'Создана операция ' + result.operationId + '.'
                                : 'Новая операция не создана. Состояние изменилось или расчет уже ожидает обработки.';
                        }
                        catch (error)
                        {
                            if (!disposed && current === generation)
                            {
                                launchResult.textContent = 'Запуск не подтвержден. Проверьте состояние перед новым запуском.';
                            }
                            throw error;
                        }
                    }
                    const data = await api(null, signal);
                    if (disposed || current !== generation) { return data; }
                    revision = data.revision;

                    // Дайте mountReportView обработать ответ перед завершением
                    setTimeout(() => {
                        if (disposed || current !== generation) { return; }
                        if (data.status !== 'queued')
                        {
                            stop();
                            apply(data);
                            status.textContent = 'Состояние проверено. Наблюдение завершено.';
                        }
                    }, 0);
                    return data;
                }
                catch (error)
                {
                    if (error.status === 403 || error.status === 404)
                    {
                        // При потере доступа закрываем наблюдение и скрываем результат
                        setTimeout(() => {
                            if (disposed || current !== generation) { return; }
                            stop();
                            output.textContent = '';
                            status.textContent = 'Действие или отчет недоступны. Наблюдение завершено.';
                        }, 0);
                    }
                    throw error;
                }
            }
        });
    }

    function start()
    {
        if (!disposed && !startButton.disabled && revision !== null)
        {
            open(revision);
        }
    }

    function check()
    {
        open();
    }

    function close()
    {
        stop();
        output.textContent = '';
        status.textContent = 'Наблюдение закрыто. Операция на сервере не отменена.';
    }

    startButton.addEventListener('click', start);
    openButton.addEventListener('click', check);
    closeButton.addEventListener('click', close);
    if (BX.PULL && typeof BX.PULL.subscribe === 'function')
    {
        open();
    }
    else
    {
        status.textContent = 'Клиент Push and Pull недоступен.';
        openButton.disabled = true;
    }

    return {
        destroy() {
            disposed = true;
            stop();
            startButton.removeEventListener('click', start);
            openButton.removeEventListener('click', check);
            closeButton.removeEventListener('click', close);
        }
    };
}
```

## Антипаттерны

### ❌ Повторный `start` после потери ответа
```js
// ПЛОХО: при сетевой ошибке создаст вторую операцию
await api('start', signal, {revision}).catch(() => api('start', signal, {revision}));
```
**Почему плохо:** неизвестно, сохранил ли сервер первое задание; повтор создает лишнюю операцию.
**Как надо:** сбрасывать `launch` до ожидания ответа и проверять состояние чтением.

### ❌ Применение ответа закрытого экземпляра
**Почему плохо:** поздний ответ меняет DOM после `close()` и вводит пользователя в заблуждение.
**Как надо:** сравнивать `generation` после каждого `await` и проверять `disposed`.

## Чек-лист

- [ ] `launch` сбрасывается до ожидания ответа `start`, чтобы сетевая ошибка не повторяла запуск?
- [ ] После каждого `await` проверяются `disposed` и совпадение `generation`?
- [ ] `stop()` очищает таймер, вызывает `destroyView()`, отменяет запрос и запрещает кнопку запуска?
- [ ] При `403` и `404` наблюдение закрывается и выводится сообщение о недоступности?
- [ ] `finalRead` выполняет одно чтение без повторного запуска операции?

## Связанные разделы

- @docs/modules/pull/javascript-client/report-view.md — базовая функция наблюдения.
- @docs/modules/pull/background-operation/operation-api.md — контракт API.
