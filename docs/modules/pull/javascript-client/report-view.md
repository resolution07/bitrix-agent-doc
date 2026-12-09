---
title: "Функция наблюдения mountReportView"
description: "Готовая реализация подписки, чтения состояния, проверки версии, контрольного таймера и корректного завершения наблюдения."
ai_summary: "mountReportView подписывает интерфейс на команды и статус, читает отчет, объединяет команды во время запроса и возвращает destroy. Функция проверяет формат ответа, revision и очищает данные при ошибке."
tags: [bitrix, pull, javascript, mountreportview, revision, destroy]
---

# Функция наблюдения mountReportView

## Описание

`mountReportView` подписывает интерфейс на команды, читает отчет и возвращает функцию `destroy` для завершения наблюдения. Сохраните реализацию в `/local/pull-demo/report-view.js` и подключайте файл до первого вызова функции.

Объект параметров:

- `reportId` — числовой идентификатор открытого отчета;
- `output` — DOM-элемент для текста отчета;
- `status` — отдельный DOM-элемент для результата проверки;
- `readReport` — функция чтения данных приложения.

`readReport` принимает `reportId` и `AbortSignal`, возвращает `Promise` с объектом `{ reportId, revision, text }` и отклоняется при ошибке, в том числе при отсутствии доступа. `revision` — безопасное целое JavaScript от `0` до `Number.MAX_SAFE_INTEGER`.

В примере контрольное чтение повторяется каждые 30 секунд, запрос ограничен 10 секундами. Эти интервалы не определяют задержку доставки Push and Pull; в фоновой вкладке браузер может замедлять таймеры.

## Границы

- Покрывает: функцию `mountReportView` — подписку, чтение состояния, проверку `revision`, контрольный таймер и возврат `destroy`.
- Не покрывает: управление кнопками и тайм-аутом ожидания, серверный обработчик состояния.
- Правила чтения и версии — `@docs/modules/pull/javascript-client/state-and-reconnect.md`; серверный обработчик — `@docs/modules/pull/javascript-client/saved-state-server.md`.

## Параметры

- `reportId` — идентификатор объекта.
- `output`, `status` — элементы страницы.
- `readReport(reportId, signal)` — чтение состояния.
- Возврат — функция `destroy()`.

## Пример

```js
function mountReportView({ reportId, output, status, readReport })
{
    // Состояние интерфейса и очереди запросов
    let disposed = false;
    let running = false;
    let pending = false;
    let revision = -1;
    let request = null;

    async function refresh()
    {
        if (disposed)
        {
            return;
        }

        // Если запрос уже идет, запланируйте чтение после его завершения
        pending = true;
        if (running)
        {
            return;
        }

        running = true;
        try
        {
            // Команды во время запроса объединяются в повторное чтение
            while (pending && !disposed)
            {
                pending = false;
                // Ограничьте время чтения и сохраните возможность отмены
                request = new AbortController();
                const timeout = setTimeout(() => request.abort(), 10000);

                try
                {
                    const data = await readReport(reportId, request.signal);
                    // Не обновляйте интерфейс, закрытый во время запроса
                    if (disposed)
                    {
                        return;
                    }

                    // Проверьте объект и формат ответа перед выводом
                    if (!data || data.reportId !== reportId
                        || !Number.isSafeInteger(data.revision) || data.revision < 0
                        || typeof data.text !== 'string')
                    {
                        throw new Error('Некорректный ответ чтения отчета');
                    }

                    // Не заменяйте показанные данные более старым состоянием
                    if (data.revision >= revision)
                    {
                        revision = data.revision;
                        output.textContent = data.text;
                        status.textContent = 'Состояние проверено.';
                    }
                    else
                    {
                        status.textContent = 'Получена старая версия. Нужна повторная проверка.';
                    }
                }
                catch (error)
                {
                    if (!disposed)
                    {
                        // Очистите данные при ошибке, в том числе при отказе в доступе
                        output.textContent = '';
                        status.textContent = 'Не удалось прочитать отчет. Проверка повторится.';
                    }
                }
                finally
                {
                    clearTimeout(timeout);
                    request = null;
                }
            }
        }
        finally
        {
            running = false;
        }
    }

    // Сначала подписка, затем первоначальное чтение
    const unsubscribe = BX.PULL.subscribe({
        moduleId: 'example.reports',
        callback: function (data) {
            if ((data.command === 'reportReady' || data.command === 'reportFailed')
                && data.params && data.params.reportId === reportId)
            {
                refresh();
            }
        }
    });

    // Перечитайте отчет при первом подключении и восстановлении связи
    const unsubscribeStatus = BX.PULL.subscribe({
        type: BX.PullClient.SubscriptionType.Status,
        callback: function (data) {
            if (data.status === 'online')
            {
                refresh();
            }
        }
    });

    function onVisible()
    {
        if (document.visibilityState === 'visible')
        {
            refresh();
        }
    }

    // Контрольное чтение обнаружит изменения даже без pull-команды
    window.addEventListener('online', refresh);
    document.addEventListener('visibilitychange', onVisible);
    const timer = setInterval(refresh, 30000);
    refresh();

    return function destroy()
    {
        if (disposed)
        {
            return;
        }

        // Освободите подписки и таймеры, затем отмените незавершенное чтение
        disposed = true;
        unsubscribe();
        unsubscribeStatus();
        clearInterval(timer);
        window.removeEventListener('online', refresh);
        document.removeEventListener('visibilitychange', onVisible);
        if (request)
        {
            request.abort();
        }
    };
}
```

## Антипаттерны

### ❌ Параллельные чтения на каждую команду
```js
// ПЛОХО: поток команд создает неограниченные запросы
BX.PULL.subscribe({
    moduleId: 'example.reports',
    callback: function () {
        readReport(42, null).then(data => output.textContent = data.text);
    }
});
```
**Почему плохо:** быстрые команды запускают конкурирующие запросы, и более старый ответ может прийти позже.
**Как надо:** объединять команды через флаг `pending` и проверять `revision`.

### ❌ Обновление интерфейса после закрытия
**Почему плохо:** поздний ответ меняет DOM закрытого представления и оставляет ссылки на удаленные элементы.
**Как надо:** проверять `disposed` после каждого `await` и отменять запрос в `destroy()`.

## Чек-лист

- [ ] `readReport` принимает `reportId` и `AbortSignal` и возвращает `{reportId, revision, text}`?
- [ ] `revision` проверяется как безопасное целое от `0`?
- [ ] Команды во время запроса объединяются флагом `pending`, а не создают новые запросы?
- [ ] `destroy` отменяет запрос и снимает подписки и таймер?
- [ ] После каждого `await` проверяется `disposed`?
- [ ] Текст отчета выводится через `textContent`, а не через `innerHTML`?

## Связанные разделы

- @docs/modules/pull/javascript-client/state-and-reconnect.md — правила чтения и версии.
- @docs/modules/pull/javascript-client/saved-state-server.md — серверный обработчик состояния.
