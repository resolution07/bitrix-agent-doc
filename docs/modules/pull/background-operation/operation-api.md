---
title: "HTTP API операции"
description: "Обработчик operation.php: чтение, подтверждение наблюдения и запуск расчета с проверкой версии, прав и CSRF-токена."
ai_summary: "GET читает состояние, POST observe добавляет подписку, POST start создает задание при совпадении revision. started: true подтверждает сохранение задания, false — конфликт версии или уже ожидающую операцию."
tags: [bitrix, pull, background, api, revision, start]
---

# HTTP API операции

## Описание

Обработчик `operation.php` поддерживает три операции. Во всех запросах передавайте `reportId=42` в URL, включая POST. Для доступа нужна авторизованная сессия пользователя из `READERS`.

| Операция | Метод и URL | Обязательные поля | Результат |
|---|---|---|---|
| Прочитать состояние | `GET /local/pull-demo/operation.php?reportId=42` | Нет | Состояние, `canStart`, `started: null` |
| Подтвердить наблюдение | `POST` | `action=observe`, `sessid` | Подписка и состояние |
| Запустить расчет | `POST` | `action=start`, `sessid`, `revision` | `started: true` или `false` |

Поля POST передавайте как `application/x-www-form-urlencoded`. `sessid` содержит CSRF-токен из `BX.bitrix_sessid()`, `revision` — строковое представление последней прочитанной версии.

При успехе обработчик возвращает HTTP `200` и JSON с состоянием. Конфликт версии тоже возвращает `200`, но с `started: false`. Ошибка возвращает JSON `{"error": "..."}` и статус: `400` — неверное действие или версия, `403` — отказ в доступе или токене, `404` — другой `reportId`, `405` — неподдерживаемый метод, `503` — модуль `pull` недоступен для `observe`, `500` — внутренняя ошибка.

`started: true` подтверждает только сохранение задания; выполнение подтвердят состояния `ready` или `failed`.

## Границы

- Покрывает: обработчик `operation.php` — GET-чтение, `action=observe`, `action=start`, проверку `revision`, `canStart` и `check_bitrix_sessid()`.
- Не покрывает: клиентскую логику ожидания и сохранение результата фоновым обработчиком.
- Клиентское ожидание — `@docs/modules/pull/background-operation/client-timeout.md`; сохранение результата — `@docs/modules/pull/background-operation/worker.md`.

## Параметры

- `action` — `observe` или `start`.
- `revision` — ожидаемая версия для `start`.
- `canStart` — право на запуск, проверяется повторно.
- `started` — результат создания задания.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\Main\Web\Json;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_before.php';
require_once $_SERVER['DOCUMENT_ROOT'] . '/local/php_interface/pull-report-demo.php';

header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');
$httpStatus = 200;
$started = null;

try
{
    $userId = (int)$USER->GetID();
    if (!$USER->IsAuthorized() || !PullReportDemo::canRead($userId))
    {
        throw new RuntimeException('Нет доступа к отчету.', 403);
    }
    if (($_GET['reportId'] ?? '') !== '42')
    {
        throw new RuntimeException('Отчет не найден.', 404);
    }

    if ($_SERVER['REQUEST_METHOD'] === 'POST')
    {
        // Все изменяющие действия требуют токен текущей сессии
        if (!check_bitrix_sessid())
        {
            throw new RuntimeException('Обновите страницу.', 403);
        }
        $action = $_POST['action'] ?? '';
        if ($action === 'observe')
        {
            // Подтверждаем наблюдение до чтения состояния
            if (!Loader::includeModule('pull'))
            {
                throw new RuntimeException('Модуль pull недоступен.', 503);
            }
            CPullWatch::Add($userId, PullReportDemo::TAG);
            $state = PullReportDemo::state();
        }
        elseif ($action === 'start')
        {
            // Право на запуск проверяется заново при каждом POST-запросе
            if (!PullReportDemo::canStart($userId))
            {
                throw new RuntimeException('Нет права запускать отчет.', 403);
            }
            $expectedRevision = filter_var($_POST['revision'] ?? null, FILTER_VALIDATE_INT);
            if ($expectedRevision === false || $expectedRevision === null || $expectedRevision < 0)
            {
                throw new RuntimeException('Некорректная версия отчета.', 400);
            }

            $started = false;
            // Блокировка в state() делает проверку версии и запись одной операцией
            $state = PullReportDemo::state(static function (array $state) use ($expectedRevision, $userId, &$started) {
                // Повтор старого запроса не создает еще одну операцию
                if ($state['revision'] !== $expectedRevision || $state['status'] === 'queued')
                {
                    return $state;
                }
                $started = true;
                $state['operationId'] = bin2hex(random_bytes(16));
                $state['revision']++;
                $state['status'] = 'queued';
                $state['text'] = 'Отчет 42 ожидает фонового обработчика.';
                $state['initiatorId'] = $userId;
                return $state;
            });
        }
        else
        {
            throw new RuntimeException('Неизвестное действие.', 400);
        }
    }
    elseif ($_SERVER['REQUEST_METHOD'] === 'GET')
    {
        $state = PullReportDemo::state();
    }
    else
    {
        throw new RuntimeException('Метод не поддерживается.', 405);
    }

    $result = PullReportDemo::publicState($state);
    // Клиент получает право на запуск, но не внутренний initiatorId
    $result['canStart'] = PullReportDemo::canStart($userId);
    $result['started'] = $started;
}
catch (Throwable $exception)
{
    // Неизвестные ошибки не раскрывают внутренние детали хранилища
    $httpStatus = in_array($exception->getCode(), [400, 403, 404, 405, 503], true)
        ? $exception->getCode() : 500;
    $result = ['error' => $httpStatus === 500 ? 'Ошибка хранилища.' : $exception->getMessage()];
}

http_response_code($httpStatus);
CMain::FinalActions(Json::encode($result));
```

## Антипаттерны

### ❌ Проверка версии вне блокировки
```php
// ПЛОХО: два запроса создадут две операции
$state = PullReportDemo::state();
if ($state['revision'] === $expectedRevision) { saveQueued($state); }
```
**Почему плохо:** между чтением и записью состояние может измениться, и проверка станет недействительной.
**Как надо:** выполнять сравнение и запись внутри одного вызова `state()` под блокировкой.

### ❌ Проверка `canStart` только в браузере
**Почему плохо:** блокировка кнопки не защищает от прямого POST.
**Как надо:** повторно проверять право на сервере при каждом запросе запуска.

### ❌ Передача `action` без CSRF-токена
**Почему плохо:** запрос можно подделать от имени авторизованного пользователя.
**Как надо:** проверять `check_bitrix_sessid()` для всех изменяющих действий.

## Чек-лист

- [ ] `check_bitrix_sessid()` вызывается для всех POST-действий?
- [ ] Сравнение `revision` и запись выполняются внутри одного вызова `state()` под блокировкой?
- [ ] `canStart` проверяется на сервере в каждом запросе `start`?
- [ ] При конфликте версии ответ содержит `started: false` при HTTP `200`?
- [ ] Код ошибки ограничен `400`, `403`, `404`, `405`, `503`, иначе `500`?

## Связанные разделы

- @docs/modules/pull/background-operation/worker.md — сохранение результата.
- @docs/modules/pull/background-operation/client-timeout.md — клиентская логика.
