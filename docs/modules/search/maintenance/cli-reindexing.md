---
title: "CLI-сценарий переиндексации с сохранением состояния"
description: "Пошаговый запуск CSearch::ReIndexAll() из командной строки: файл состояния, блокировка flock, статусы continue, done и locked."
ai_summary: "Сценарий выполняет один шаг за запуск и хранит состояние в JSON-файле вне публичной части. Блокировка flock закрепляет индекс за заданием. Планировщик повторяет вызов при статусе continue, а locked и код 2 означают занятость."
tags: [bitrix, search, maintenance, cli, reindexing, state]
---

# CLI-сценарий переиндексации с сохранением состояния

## Описание

Пример выполняет один шаг за один запуск CLI-сценария. Сценарий подключает `prolog_before.php`, чтобы инициализировать Bitrix Framework перед вызовом `Loader::includeModule()`. При сохранении блока в отдельный PHP-файл добавьте в начало открывающий тег `<?php` (в примере ниже он уже есть).

Сценарий печатает JSON со статусом `continue`, `done` или `locked`. Поле `indexedTotal` содержит общий счетчик документов с начала прохода. Планировщик должен повторять вызов после `continue`. Статус `locked` и код завершения `2` означают, что другой процесс выполняет шаг или общий индекс закреплен за другим незавершенным заданием. Ошибка дает код `1` и сообщение в стандартном потоке ошибок.

Не публикуйте сценарий как страницу без авторизации: переиндексация меняет общий индекс и создает нагрузку на все источники.

## Границы

- Покрывает: CLI-сценарий шага `CSearch::ReIndexAll()` — JSON-файл состояния, блокировку `flock` и статусы `continue`, `done`, `locked`.
- Не покрывает: параметры `ReIndexAll()` и восстановление после потерянного состояния.
- Параметры метода — `@docs/modules/search/maintenance/run-and-resume.md`; восстановление — `@docs/modules/search/maintenance/resume.md`.

## Как выбрать

- Если запуск идёт из планировщика — один шаг за вызов и статус `continue` для повтора.
- Если нужна полная переиндексация — `$full = true` и пустое начальное состояние.

## Параметры

- `BITRIX_DOCUMENT_ROOT` — абсолютный путь к корню установки с каталогом `/bitrix`.
- `SEARCH_REINDEX_STATE_FILE` — абсолютный путь к файлу состояния вне публичной части. Каталог должен существовать и быть доступен на запись, а файловая система должна поддерживать атомарную замену через `rename()`.
- `SEARCH_REINDEX_LOCK_FILE` — абсолютный путь к общему файлу блокировки вне публичной части. Один и тот же путь нужен для всех запусков этого сценария.

Используйте отдельный файл состояния для каждого задания. Не меняйте путь, режим, область и очистку подсказок до завершения. После статуса `done` файл состояния сохраняет итоговый счетчик: архивируйте или удалите его перед повторным использованием.

## Пример

```php
<?php

use Bitrix\Main\Loader;

function saveSearchReindexJob(string $stateFile, array $job): void
{
    $stateDirectory = dirname($stateFile);
    $jobJson = json_encode(
        $job,
        JSON_THROW_ON_ERROR | JSON_PRETTY_PRINT
    );

    $temporaryStateFile = tempnam(
        $stateDirectory,
        basename($stateFile) . '.'
    );
    if ($temporaryStateFile === false)
    {
        throw new \RuntimeException('Не удалось создать временный файл состояния');
    }

    try
    {
        if (file_put_contents($temporaryStateFile, $jobJson, LOCK_EX) === false)
        {
            throw new \RuntimeException('Не удалось записать временное состояние');
        }

        if (!rename($temporaryStateFile, $stateFile))
        {
            throw new \RuntimeException('Не удалось заменить файл состояния');
        }
    }
    finally
    {
        if (is_file($temporaryStateFile))
        {
            unlink($temporaryStateFile);
        }
    }
}

function releaseSearchReindexJob($lockHandle): void
{
    rewind($lockHandle);
    if (!ftruncate($lockHandle, 0) || !fflush($lockHandle))
    {
        throw new \RuntimeException('Не удалось освободить индекс для других заданий');
    }
}

function runSearchReindexStep(
    string $stateFile,
    string $lockFile,
    bool $full,
    int $stepSeconds,
    bool $clearSuggest,
    array $initialState
): array
{
    if ($stepSeconds <= 0)
    {
        throw new \InvalidArgumentException('Длительность шага должна быть положительной');
    }

    if ($full && $initialState !== [])
    {
        throw new \InvalidArgumentException(
            'Полную переиндексацию нельзя ограничивать сайтом или модулем'
        );
    }

    $stateDirectory = dirname($stateFile);
    if (!is_dir($stateDirectory) || !is_writable($stateDirectory))
    {
        throw new \RuntimeException('Каталог состояния недоступен для записи');
    }

    $lockDirectory = dirname($lockFile);
    if (!is_dir($lockDirectory) || !is_writable($lockDirectory))
    {
        throw new \RuntimeException('Каталог файла блокировки недоступен для записи');
    }

    if ($stateFile === $lockFile)
    {
        throw new \InvalidArgumentException(
            'Файл состояния и файл блокировки должны различаться'
        );
    }

    // Заблокировать шаг и проверить владельца задания
    $lockHandle = fopen($lockFile, 'c+');
    if ($lockHandle === false)
    {
        throw new \RuntimeException('Не удалось открыть файл блокировки');
    }

    if (!flock($lockHandle, LOCK_EX | LOCK_NB))
    {
        fclose($lockHandle);

        return [
            'status' => 'locked',
            'indexedTotal' => null,
        ];
    }

    try
    {
        $jobId = hash('sha256', $stateFile);
        rewind($lockHandle);
        $activeJobContents = stream_get_contents($lockHandle);
        if ($activeJobContents === false)
        {
            throw new \RuntimeException('Не удалось прочитать файл блокировки');
        }

        $activeJobId = trim($activeJobContents);

        if ($activeJobId !== '' && !hash_equals($activeJobId, $jobId))
        {
            return [
                'status' => 'locked',
                'indexedTotal' => null,
            ];
        }

        if ($activeJobId === '')
        {
            rewind($lockHandle);
            if (!ftruncate($lockHandle, 0))
            {
                throw new \RuntimeException('Не удалось очистить файл блокировки');
            }

            $writtenBytes = fwrite($lockHandle, $jobId);
            if ($writtenBytes !== strlen($jobId) || !fflush($lockHandle))
            {
                throw new \RuntimeException('Не удалось закрепить индекс за заданием');
            }
        }

        // Продолжить прежнее задание или подготовить первый шаг
        $state = $initialState;
        if (is_file($stateFile))
        {
            $stateJson = file_get_contents($stateFile);
            if ($stateJson === false)
            {
                throw new \RuntimeException('Не удалось прочитать состояние');
            }

            try
            {
                $job = json_decode(
                    $stateJson,
                    true,
                    512,
                    JSON_THROW_ON_ERROR
                );
            }
            catch (\JsonException $exception)
            {
                throw new \RuntimeException(
                    'Файл состояния поврежден. '
                    . 'Сохраните его для диагностики и начните проход заново',
                    0,
                    $exception
                );
            }

            if (
                !is_array($job)
                || !array_key_exists('status', $job)
                || !array_key_exists('full', $job)
                || !array_key_exists('clearSuggest', $job)
                || !array_key_exists('scope', $job)
                || !array_key_exists('state', $job)
                || !array_key_exists('indexedTotal', $job)
                || !in_array($job['status'], ['continue', 'done'], true)
                || $job['full'] !== $full
                || $job['clearSuggest'] !== $clearSuggest
                || $job['scope'] !== $initialState
                || !is_array($job['state'])
                || !is_int($job['indexedTotal'])
            )
            {
                throw new \RuntimeException('Состояние не соответствует запуску');
            }

            if ($job['status'] === 'done')
            {
                releaseSearchReindexJob($lockHandle);

                return [
                    'status' => 'done',
                    'indexedTotal' => $job['indexedTotal'],
                ];
            }

            $state = $job['state'];
        }

        // Выполнить один ограниченный по времени шаг
        $result = \CSearch::ReIndexAll(
            $full,
            $stepSeconds,
            $state,
            $clearSuggest
        );

        if (is_array($result))
        {
            // Сохранить состояние для следующего запуска
            $indexedTotal = (int)$result['CNT'];
            saveSearchReindexJob(
                $stateFile,
                [
                    'status' => 'continue',
                    'full' => $full,
                    'clearSuggest' => $clearSuggest,
                    'scope' => $initialState,
                    'state' => $result,
                    'indexedTotal' => $indexedTotal,
                ]
            );

            return [
                'status' => 'continue',
                'indexedTotal' => $indexedTotal,
            ];
        }

        $indexedTotal = (int)$result;
        saveSearchReindexJob(
            $stateFile,
            [
                'status' => 'done',
                'full' => $full,
                'clearSuggest' => $clearSuggest,
                'scope' => $initialState,
                'state' => [],
                'indexedTotal' => $indexedTotal,
            ]
        );

        releaseSearchReindexJob($lockHandle);

        return [
            'status' => 'done',
            'indexedTotal' => $indexedTotal,
        ];
    }
    finally
    {
        flock($lockHandle, LOCK_UN);
        fclose($lockHandle);
    }
}

$stateFile = getenv('SEARCH_REINDEX_STATE_FILE');
if (!is_string($stateFile) || $stateFile === '')
{
    fwrite(STDERR, "Задайте SEARCH_REINDEX_STATE_FILE\n");
    exit(1);
}

$lockFile = getenv('SEARCH_REINDEX_LOCK_FILE');
if (!is_string($lockFile) || $lockFile === '')
{
    fwrite(STDERR, "Задайте SEARCH_REINDEX_LOCK_FILE\n");
    exit(1);
}

$documentRoot = getenv('BITRIX_DOCUMENT_ROOT');
if (!is_string($documentRoot) || $documentRoot === '')
{
    fwrite(STDERR, "Задайте BITRIX_DOCUMENT_ROOT\n");
    exit(1);
}

$_SERVER['DOCUMENT_ROOT'] = rtrim($documentRoot, '/\\');

try
{
    require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_before.php';

    if (!Loader::includeModule('search'))
    {
        throw new \RuntimeException('Модуль search не установлен');
    }

    $full = false;
    $stepSeconds = 15;
    $clearSuggest = false;
    $initialState = [
        'SITE_ID' => 's1',
        'MODULE_ID' => 'vendor.docs',
    ];

    $progress = runSearchReindexStep(
        $stateFile,
        $lockFile,
        $full,
        $stepSeconds,
        $clearSuggest,
        $initialState
    );

    // Передать результат планировщику через стандартный вывод
    echo json_encode($progress, JSON_THROW_ON_ERROR) . PHP_EOL;
    exit($progress['status'] === 'locked' ? 2 : 0);
}
catch (\Throwable $exception)
{
    fwrite(STDERR, $exception->getMessage() . PHP_EOL);
    exit(1);
}
```

Для полной переиндексации задайте `$full = true` и `$initialState = []`.

## Антипаттерны

### ❌ Общий файл состояния для нескольких заданий
**Почему плохо:** шаги разных проходов смешиваются, и продолжение применяет состояние чужого задания.
**Как надо:** использовать отдельный файл состояния для каждого задания.

### ❌ Расчет на файловую блокировку для всех видов переиндексации
**Почему плохо:** переиндексация из административного раздела или другого кода не учитывает эту блокировку.
**Как надо:** не запускать ее одновременно со сценарием.

### ❌ Повторный запуск с прежним файлом после `done`
**Почему плохо:** сценарий вернет сохраненный результат без нового прохода.
**Как надо:** архивировать или удалять файл состояния перед повторным использованием.

## Чек-лист

- [ ] Файл состояния и файл блокировки лежат вне публичной части?
- [ ] Для каждого задания используется отдельный файл состояния?
- [ ] Код завершения `2` и статус `locked` обрабатываются планировщиком?
- [ ] Файл состояния архивируется или удаляется после `done`?
- [ ] Состояние сохраняется атомарной заменой через `rename()`?

## Связанные разделы

- @docs/modules/search/maintenance/run-and-resume.md — параметры `ReIndexAll()`.
- @docs/modules/search/maintenance/resume.md — восстановление после остановки.
- @docs/modules/search/maintenance/safe-run.md — подготовка запуска.
