---
title: "Фоновый обработчик и отправка результата"
description: "CLI-обработчик worker.php: изменение только задания queued, сохранение ready или failed и отправка команды после сохранения."
ai_summary: "Worker меняет только ожидающее задание под блокировкой, затем выбирает наблюдателей с действующим доступом и отправляет команду. При ошибке расчета состояние failed. Если AddByUsers вернул false, результат остается доступен через HTTP."
tags: [bitrix, pull, background, worker, cli, addbyusers]
---

# Фоновый обработчик и отправка результата

## Описание

Фоновый обработчик сначала сохраняет `ready` или `failed`, затем выбирает наблюдателей с действующим доступом и отправляет команду. Он не использует текущего браузерного пользователя.

CLI-скрипт запускается из корня сайта и загружает тот же пролог, что HTTP-обработчик. Константа `NOT_CHECK_PERMISSIONS` позволяет пройти пролог закрытого сайта без браузерной авторизации; доступ к запуску ограничьте средствами сервера. Прикладную проверку прав инициатора выполняет `canStart`, проверку адресатов — `canRead`.

Флаг `--fail` проверяет ошибку расчета, `--silent` — пропущенное уведомление. Повторный запуск после `ready` или `failed` не выполняет расчет и не увеличивает версию.

Метод `CPullWatch::GetUserList` возвращает идентификаторы с серверным наблюдением по тегу. Пример фильтрует их через `canRead` и использует адресную отправку. В команде нет текста результата — HTTP API повторно проверяет доступ перед его выдачей.

Если `AddByUsers` возвращает `false`, обработчик сообщает об отказе в STDERR и завершается с кодом `1`. Сохраненное состояние остается доступным через HTTP.

## Границы

- Покрывает: CLI-обработчик `worker.php` — изменение только задания `queued`, сохранение `ready` или `failed`, адресную отправку через `AddByUsers`.
- Не покрывает: хранилище и блокировку состояния, сквозные проверки.
- Хранилище и блокировка — `@docs/modules/pull/background-operation/shared-state.md`; сквозные проверки — `@docs/modules/pull/background-operation/verification.md`.

## Параметры

- `--fail` — смоделировать ошибку расчета.
- `--silent` — сохранить результат без уведомления.
- `$changed` — было ли изменено ожидающее задание.
- `$recipients` — наблюдатели с подтвержденным доступом.

## Пример

```php
<?php

use Bitrix\Main\Application;
use Bitrix\Main\Loader;

if (PHP_SAPI !== 'cli')
{
    http_response_code(404);
    exit;
}

// CLI запускается из корня сайта и загружает тот же пролог, что и HTTP-обработчик
$_SERVER['DOCUMENT_ROOT'] = dirname(__DIR__, 2);
$_SERVER['SERVER_NAME'] = 'example.test';
define('NOT_CHECK_PERMISSIONS', true);

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_before.php';
require_once $_SERVER['DOCUMENT_ROOT'] . '/local/php_interface/pull-report-demo.php';

$exitCode = 0;
$changed = false;
// Флаги нужны для проверки ошибки расчета и пропущенного уведомления
$fail = in_array('--fail', $argv, true);
$silent = in_array('--silent', $argv, true);

try
{
    // Меняем только ожидающее задание и фиксируем результат под одной блокировкой
    $state = PullReportDemo::state(static function (array $state) use ($fail, &$changed) {
        if ($state['status'] !== 'queued')
        {
            return $state;
        }

        try
        {
            if (!PullReportDemo::canStart((int)$state['initiatorId']) || $fail)
            {
                throw new RuntimeException('Расчет остановлен.');
            }
            // Учебный расчет не изменяет другие объекты
            $total = array_sum(range(1, 100));
            $state['status'] = 'ready';
            $state['text'] = 'Отчет 42 готов. Сумма: ' . $total . '.';
        }
        catch (Throwable $exception)
        {
            $state['status'] = 'failed';
            $state['text'] = 'Не удалось сформировать отчет 42.';
        }

        // Новая версия позволяет отличить завершенный расчет от queued
        $state['revision']++;
        $changed = true;
        return $state;
    });

    if ($changed && !$silent)
    {
        // Публикуем команду только после сохранения ready или failed
        if (!Loader::includeModule('pull'))
        {
            throw new RuntimeException('Результат сохранен, но модуль pull недоступен.');
        }

        // Серверная подписка не заменяет актуальную проверку прав
        $recipients = [];
        foreach (CPullWatch::GetUserList(PullReportDemo::TAG) as $userId)
        {
            if (PullReportDemo::canRead((int)$userId))
            {
                $recipients[] = (int)$userId;
            }
        }

        if ($recipients !== [])
        {
            // В команде нет результата: браузер прочитает его через HTTP API
            $accepted = CPullStack::AddByUsers($recipients, [
                'module_id' => 'example.reports',
                'command' => $state['status'] === 'ready' ? 'reportReady' : 'reportFailed',
                'params' => ['reportId' => 42],
            ]);
            if ($accepted === false)
            {
                fwrite(STDERR, "Результат сохранен, но команда не подготовлена к отправке.\n");
                $exitCode = 1;
            }
        }
    }

    fwrite(STDOUT, $changed ? "Результат сохранен.\n" : "Нет ожидающего задания.\n");
}
catch (Throwable $exception)
{
    fwrite(STDERR, $exception->getMessage() . "\n");
    $exitCode = 1;
}

Application::getInstance()->terminate($exitCode);
```

## Антипаттерны

### ❌ Отправка уведомления из обработчика события с повторным сохранением
```php
// ПЛОХО: обработчик может вызвать себя
function onReportSaved($id) {
    saveReport($id);
    CPullStack::AddByUser($userId, $command);
}
```
**Почему плохо:** повторное сохранение внутри обработчика вызывает тот же обработчик и создает цикл.
**Как надо:** проверять переход состояния и идентификатор операции; повтор события должен давать максимум повторное уведомление.

### ❌ Замена готового результата ошибкой из-за сбоя уведомления
```php
// ПЛОХО: сбой публикации откатывает успешный расчет
if ($accepted === false) { saveFailed($state); }
```
**Почему плохо:** результат уже сохранен и доступен через HTTP; ошибка уведомления не означает ошибку операции.
**Как надо:** оставлять `ready` и отдельно сообщать об отказе подготовки команды.

### ❌ Длительный расчет под файловой блокировкой
**Почему плохо:** второй процесс ждет освобождения блокировки, а не выполняет работу.
**Как надо:** захватывать задание под блокировкой, а расчет выполнять вне нее.

## Чек-лист

- [ ] Обработчик меняет только задание в состоянии `queued`?
- [ ] Результат `ready` или `failed` сохраняется до отправки команды?
- [ ] Наблюдатели фильтруются через `canRead` перед `AddByUsers`?
- [ ] При `false` от `AddByUsers` состояние `ready` сохраняется?
- [ ] Длительный расчет выполняется вне файловой блокировки?

## Связанные разделы

- @docs/modules/pull/background-operation/shared-state.md — хранилище и блокировка.
- @docs/modules/pull/background-operation/verification.md — сквозные проверки.
