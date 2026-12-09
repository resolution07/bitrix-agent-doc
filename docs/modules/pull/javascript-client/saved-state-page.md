---
title: "Страница с сохраненным состоянием"
description: "Файл report.php: чтение отчета через HTTP API, управление наблюдением, сохранение с командой и без нее."
ai_summary: "Страница подключает report-view.js, создает один экземпляр наблюдения и сохраняет отчет через report-state.php. Ответ сохранения меняет только строку диагностики, а текст обновляет mountReportView после чтения."
tags: [bitrix, pull, javascript, page, state, mountreportview]
---

# Страница с сохраненным состоянием

## Описание

Файл `/local/pull-demo/report.php` показывает сохраненный отчет и управляет наблюдением. Кнопки сохраняют отчет с отправкой команды или без нее. Для этой проверки файл `send.php` из быстрого старта больше не нужен.

Страница подключает `report-view.js` до первого вызова `mountReportView`, создает один экземпляр наблюдения и сохраняет возвращенную функцию `destroy`. Повторное открытие не создает вторую подписку.

Сохранение отправляет POST с `sessid` и `notify`. Ответ сохранения меняет только строку `report-save-result`; текст отчета обновляет `mountReportView` после GET-запроса. Поэтому страница получит сохраненное состояние и без новой команды.

Чтение выполняется с `cache: 'no-store'` и поддержкой отмены через `AbortSignal`. При закрытии наблюдения страница очищает показанные данные.

## Границы

- Покрывает: страницу `/local/pull-demo/report.php` — один экземпляр `mountReportView`, сохранение через `report-state.php`, `notify` и `sessid`.
- Не покрывает: серверный обработчик состояния и сценарии проверки восстановления.
- Функция наблюдения — `@docs/modules/pull/javascript-client/report-view.md`; проверки восстановления — `@docs/modules/pull/javascript-client/saved-state-verification.md`.

## Параметры

- `reportId` — идентификатор учебного отчета `42`.
- `notify` — `1` отправить команду, `0` сохранить без команды.
- `destroy` — функция завершения наблюдения.
- `BX.bitrix_sessid()` — CSRF-токен для POST.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\Main\UI\Extension;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

$APPLICATION->SetTitle('Сохраненное состояние и Push and Pull');

if (!$USER->IsAuthorized())
{
    echo '<p>Войдите на сайт и откройте страницу повторно.</p>';
}
elseif (!Loader::includeModule('pull'))
{
    echo '<p>Модуль pull недоступен.</p>';
}
else
{
    Extension::load('pull.client');
    ?>
    <p id="report-output" aria-live="polite"></p>
    <p id="report-check"></p>
    <p id="report-save-result" aria-live="polite"></p>
    <button id="report-save" type="button">Сохранить и отправить команду</button>
    <button id="report-save-silent" type="button">Сохранить без команды</button>
    <button id="report-close" type="button">Закрыть наблюдение</button>
    <button id="report-open" type="button" disabled>Открыть наблюдение</button>

    <!-- Подключите функцию наблюдения до ее первого вызова -->
    <script src="/local/pull-demo/report-view.js"></script>
    <script>
    BX.ready(function () {
        const output = document.getElementById('report-output');
        const status = document.getElementById('report-check');
        const saveResult = document.getElementById('report-save-result');
        const saveButton = document.getElementById('report-save');
        const silentButton = document.getElementById('report-save-silent');
        const closeButton = document.getElementById('report-close');
        const openButton = document.getElementById('report-open');

        if (!BX.PULL || typeof BX.PULL.subscribe !== 'function')
        {
            status.textContent = 'Клиент Push and Pull недоступен.';
            [saveButton, silentButton, closeButton, openButton].forEach(button => {
                button.disabled = true;
            });
            return;
        }

        // Читайте сохраненное состояние без кеша с поддержкой отмены
        async function readReport(reportId, signal)
        {
            const response = await fetch('/local/pull-demo/report-state.php?reportId=' + reportId, {
                credentials: 'same-origin',
                cache: 'no-store',
                signal: signal
            });
            if (!response.ok)
            {
                throw new Error('Ошибка чтения: HTTP ' + response.status);
            }
            return response.json();
        }

        // Сохраните функцию закрытия и не создавайте повторную подписку
        let destroy = null;
        function openView()
        {
            if (destroy)
            {
                return;
            }
            destroy = mountReportView({ reportId: 42, output, status, readReport });
            openButton.disabled = true;
            closeButton.disabled = false;
        }

        // При закрытии остановите наблюдение и очистите показанные данные
        closeButton.addEventListener('click', function () {
            if (destroy)
            {
                destroy();
                destroy = null;
            }
            output.textContent = '';
            status.textContent = 'Наблюдение закрыто.';
            closeButton.disabled = true;
            openButton.disabled = false;
        });
        openButton.addEventListener('click', openView);

        // Сохраняйте отчет с командой или без нее, не повторяя POST автоматически
        async function saveReport(notify)
        {
            saveButton.disabled = true;
            silentButton.disabled = true;
            try
            {
                const response = await fetch('/local/pull-demo/report-state.php?reportId=42', {
                    method: 'POST',
                    credentials: 'same-origin',
                    body: new URLSearchParams({
                        sessid: BX.bitrix_sessid(),
                        notify: notify ? '1' : '0'
                    })
                });
                const result = await response.json();
                if (!response.ok)
                {
                    throw new Error(result.error || 'Ошибка сохранения');
                }
                // Ответ сохранения меняет только строку диагностики
                const message = result.accepted === null ? 'Команду не отправляли.'
                    : result.accepted ? 'Команда принята.' : 'Команда не принята.';
                saveResult.textContent = 'Сохранена версия ' + result.revision + '. ' + message;
            }
            catch (error)
            {
                saveResult.textContent = 'Не удалось подтвердить сохранение. Проверьте состояние чтением.';
            }
            finally
            {
                saveButton.disabled = false;
                silentButton.disabled = false;
            }
        }

        // Подключите кнопки и выполните первоначальное чтение
        saveButton.addEventListener('click', () => saveReport(true));
        silentButton.addEventListener('click', () => saveReport(false));
        openView();
    });
    </script>
    <?php
}

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php';
```

## Антипаттерны

### ❌ Обновление текста отчета из ответа сохранения
```js
// ПЛОХО: интерфейс показывает данные, которые могли не сохраниться
output.textContent = result.text;
```
**Почему плохо:** ответ POST подтверждает только сохранение и подготовку команды; текст должен обновляться после чтения состояния.
**Как надо:** менять строку диагностики, а текст отчета оставлять функции чтения.

### ❌ Создание новой подписки при каждом открытии без закрытия прежней
**Почему плохо:** старые обработчики продолжают работать и меняют скрытые элементы.
**Как надо:** хранить `destroy` и вызывать его перед повторным открытием.

## Чек-лист

- [ ] `report-view.js` подключается до первого вызова `mountReportView`?
- [ ] Страница хранит `destroy` и вызывает его перед повторным открытием?
- [ ] Ответ POST меняет только строку диагностики, а не текст отчета?
- [ ] Чтение выполняется с `cache: 'no-store'` и поддержкой `AbortSignal`?
- [ ] POST передает `sessid` из `BX.bitrix_sessid()`?

## Связанные разделы

- @docs/modules/pull/javascript-client/report-view.md — функция наблюдения.
- @docs/modules/pull/javascript-client/saved-state-verification.md — проверки восстановления.
