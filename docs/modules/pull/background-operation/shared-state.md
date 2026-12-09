---
title: "Общее состояние и проверка доступа"
description: "Класс PullReportDemo: файловое хранилище состояния, блокировка, атомарная запись и правила чтения и запуска."
ai_summary: "Состояние хранится в JSON вне корня сайта. state() читает и изменяет данные под flock, пишет во временный файл и заменяет основной. canRead и canStart задают доступ, publicState убирает initiatorId."
tags: [bitrix, pull, background, state, storage, locking]
---

# Общее состояние и проверка доступа

## Описание

Состояние должно быть общим для браузеров и фонового процесса, поэтому сессия из учебного примера не подходит. Используется один JSON-файл вне корня сайта; в рабочем модуле операции хранят в его хранилище данных.

Класс `PullReportDemo` содержит константу `TAG`, списки `READERS` и `OPERATOR`, методы `canRead()`, `canStart()`, `state()` и `publicState()`. Первый пользователь может запускать расчет, оба читают результат.

`state(?callable $change)` открывает файл блокировки, захватывает `LOCK_EX`, читает состояние, применяет функцию изменения и записывает результат во временный файл, затем заменяет основной. Блокировка охватывает чтение и изменение. Если функция изменения выбросит исключение, сохранение не начнется. Ошибка записи не должна сопровождаться командой об успехе.

`publicState()` удаляет `initiatorId`, чтобы клиент не получал внутренний идентификатор инициатора. Файловое хранилище нужно только для воспроизводимого примера на одном сервере; оно не заменяет очередь заданий, транзакционное хранилище или восстановление после аварии. Не удаляйте файл состояния во время проверки — иначе версии начнутся заново.

## Границы

- Покрывает: класс `PullReportDemo` — `state()` под `flock`, атомарную запись через временный файл, `canRead()`, `canStart()`, `publicState()`.
- Не покрывает: HTTP API состояния и отправку результата фоновым обработчиком.
- HTTP API — `@docs/modules/pull/background-operation/operation-api.md`; фоновый обработчик — `@docs/modules/pull/background-operation/worker.md`.

## Параметры

- `$directory` — каталог данных вне корня сайта.
- `$path` — файл `state.json`.
- `$lock` — файл блокировки `state.lock`.
- `$change` — функция изменения состояния.
- `READERS`, `OPERATOR` — тестовые пользователи.

## Пример

```php
final class PullReportDemo
{
    public const TAG = 'example.reports.report.42';
    private const READERS = [101, 102];
    private const OPERATOR = 101;

    public static function canRead(int $userId): bool
    {
        return in_array($userId, self::READERS, true);
    }

    public static function canStart(int $userId): bool
    {
        return $userId === self::OPERATOR && self::canRead($userId);
    }

    // Функция изменения получает текущее состояние и возвращает новое
    public static function state(?callable $change = null): array
    {
        $directory = dirname($_SERVER['DOCUMENT_ROOT']) . '/pull-report-demo';
        $path = $directory . '/state.json';
        $temporary = $directory . '/state.tmp';
        $lock = fopen($directory . '/state.lock', 'c');
        if ($lock === false)
        {
            throw new RuntimeException('Не удалось открыть файл блокировки.');
        }

        try
        {
            if (!flock($lock, LOCK_EX))
            {
                throw new RuntimeException('Не удалось заблокировать состояние.');
            }

            $state = is_file($path)
                ? json_decode(file_get_contents($path), true, 512, JSON_THROW_ON_ERROR)
                : [
                    'reportId' => 42,
                    'operationId' => null,
                    'revision' => 0,
                    'status' => 'idle',
                    'text' => 'Отчет 42 еще не запускали.',
                    'initiatorId' => null,
                ];

            if ($change !== null)
            {
                $next = $change($state);
                if ($next !== $state)
                {
                    $json = json_encode($next, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
                    if (file_put_contents($temporary, $json) !== strlen($json)
                        || !rename($temporary, $path))
                    {
                        throw new RuntimeException('Не удалось сохранить состояние.');
                    }
                    $state = $next;
                }
            }

            return $state;
        }
        finally
        {
            flock($lock, LOCK_UN);
            fclose($lock);
        }
    }

    public static function publicState(array $state): array
    {
        unset($state['initiatorId']);
        return $state;
    }
}
```

## Антипаттерны

### ❌ Запись состояния без блокировки
```php
// ПЛОХО: два процесса перезапишут результат друг друга
file_put_contents($path, json_encode($state));
```
**Почему плохо:** конкурентные чтения и записи теряют версии и могут сохранить частичное состояние.
**Как надо:** захватывать блокировку на все чтение и изменение и писать через временный файл.

### ❌ Длительный расчет под блокировкой
**Почему плохо:** второй процесс будет ждать освобождения блокировки, а не выполнять работу.
**Как надо:** выполнять длительную операцию вне блокировки, а под ней только захват задания и сохранение результата.

### ❌ Возврат `initiatorId` клиенту
**Почему плохо:** внутренний идентификатор раскрывает данные, не нужные интерфейсу, и может использоваться для обхода правил.
**Как надо:** отдавать `publicState()` без служебных полей.

## Чек-лист

- [ ] Блокировка `LOCK_EX` охватывает и чтение, и изменение состояния?
- [ ] Запись идет во временный файл с последующей заменой основного?
- [ ] Длительный расчет выполняется вне блокировки?
- [ ] `publicState()` не отдает `initiatorId`?
- [ ] При исключении в функции изменения запись не выполняется?

## Связанные разделы

- @docs/modules/pull/background-operation/operation-api.md — HTTP API состояния.
- @docs/modules/pull/background-operation/worker.md — фоновый обработчик.
