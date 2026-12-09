---
title: "Учебный обработчик состояния отчета"
description: "HTTP-обработчик report-state.php: чтение и сохранение отчета в сессии, версия revision и отправка команды после сохранения."
ai_summary: "GET читает отчет 42, POST увеличивает revision и при notify=1 отправляет команду. Состояние хранится в сессии по ключу с ID пользователя. Ответ содержит reportId, revision, text и accepted."
tags: [bitrix, pull, javascript, state, session, revision]
---

# Учебный обработчик состояния отчета

## Описание

Файл `/local/pull-demo/report-state.php` читает отчет `42`, а POST увеличивает его версию и при выборе отправки посылает команду. Код определяет владельца по текущему авторизованному пользователю.

Объект сессии получают через `Application::getInstance()->getSession()`. Методы: `has($key)` — проверить запись, `get($key)` — прочитать, `set($key, $state)` — изменить, `save()` — сохранить и освободить сессию перед отправкой команды. Ключ включает идентификатор пользователя.

Строку JSON передают в `CMain::FinalActions()`, чтобы отправить HTTP-ответ и штатно завершить приложение. Ответ содержит `reportId`, `revision`, `text` и `accepted`: `null` — отправку не запрашивали, `false` — модуль не принял команду, `true` — принял, но доставка не подтверждена.

Учебный отчет хранится в сессии и доступен только текущему пользователю. В рабочем приложении проверяйте право на объект при каждом чтении и изменении; хранение в сессии не подходит для обмена между устройствами и фоновой задачей.

## Границы

- Покрывает: обработчик `report-state.php` — GET-чтение, POST с `notify`, версию `revision`, хранение в сессии и `CMain::FinalActions()`.
- Не покрывает: клиентскую страницу управления и момент отправки команды в приложении.
- Страница управления — `@docs/modules/pull/javascript-client/saved-state-page.md`; момент отправки — `@docs/modules/pull/sending/lifecycle.md`.

## Параметры

- `GET report-state.php?reportId=42` — чтение.
- `POST` с `sessid` и `notify=0|1` — сохранение новой версии.
- `accepted` — результат подготовки команды.
- `revision` — версия состояния.

## Пример

```php
<?php

use Bitrix\Main\Application;
use Bitrix\Main\Loader;
use Bitrix\Main\Web\Json;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_before.php';

// Верните JSON без кеширования данных текущей сессии
header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');

$method = $_SERVER['REQUEST_METHOD'];
$result = [];

// Проверьте пользователя, параметры запроса и CSRF-токен перед изменением
if (!$USER->IsAuthorized())
{
    http_response_code(401);
    $result = ['error' => 'Требуется авторизация.'];
}
elseif (!in_array($method, ['GET', 'POST'], true))
{
    http_response_code(405);
    $result = ['error' => 'Используйте GET или POST.'];
}
elseif (($_GET['reportId'] ?? '') !== '42')
{
    http_response_code(404);
    $result = ['error' => 'Учебный отчет не найден.'];
}
elseif ($method === 'POST' && !check_bitrix_sessid())
{
    http_response_code(403);
    $result = ['error' => 'Проверка сессии не пройдена.'];
}
elseif ($method === 'POST' && !in_array($_POST['notify'] ?? '', ['0', '1'], true))
{
    http_response_code(400);
    $result = ['error' => 'Укажите notify: 0 или 1.'];
}
elseif (!Loader::includeModule('pull'))
{
    http_response_code(503);
    $result = ['error' => 'Модуль pull недоступен.'];
}
else
{
    // Храните учебный отчет отдельно для текущего пользователя
    $userId = (int)$USER->GetID();
    $session = Application::getInstance()->getSession();
    $key = 'pull_demo_report_42_user_' . $userId;
    $state = $session->has($key) ? $session->get($key) : [
        'reportId' => 42,
        'revision' => 0,
        'text' => 'Отчет 42 еще не изменяли.',
    ];

    // Чтение не меняет отчет, POST создает следующее состояние
    if ($method === 'POST')
    {
        $state['revision'] += 1;
        $state['text'] = 'Отчет 42: сохранена версия ' . $state['revision'] . '.';
        $session->set($key, $state);
    }

    // Сохраните сессию и освободите ее перед отправкой команды
    $session->save();
    $result = $state;
    $result['accepted'] = null;

    // Отправьте команду только после сохранения и по выбору пользователя
    if ($method === 'POST' && $_POST['notify'] === '1')
    {
        $result['accepted'] = \CPullStack::AddByUser($userId, [
            'module_id' => 'example.reports',
            'command' => 'reportReady',
            'params' => $state,
        ]) === true;
    }
}

// Отправьте ответ и выполните завершающие действия приложения
\CMain::FinalActions(Json::encode($result));
```

## Антипаттерны

### ❌ Повтор POST при сетевом сбое
```js
// ПЛОХО: каждый запрос создает новую версию
fetch(url, {method: 'POST', body}).catch(() => fetch(url, {method: 'POST', body}));
```
**Почему плохо:** POST увеличивает `revision`; автоматический повтор создает лишнюю версию отчета.
**Как надо:** при сбое читать состояние через GET и только затем решать, нужен ли новый POST.

### ❌ Отправка команды до `session->save()`
**Почему плохо:** команда может дойти до клиента раньше, чем состояние станет доступно для чтения.
**Как надо:** сохранять и освобождать сессию до вызова `CPullStack`.

### ❌ Использование сессионного состояния как общего хранилища
**Почему плохо:** данные недоступны другим устройствам и фоновым задачам.
**Как надо:** в приложении использовать постоянное хранилище с проверкой прав.

## Чек-лист

- [ ] Ключ сессии включает идентификатор пользователя?
- [ ] Сессия сохраняется и освобождается до вызова `CPullStack`?
- [ ] JSON передается в `CMain::FinalActions()`?
- [ ] `accepted` различает `null`, `false` и `true`?
- [ ] Право на отчет проверяется при каждом чтении и изменении?

## Связанные разделы

- @docs/modules/pull/javascript-client/saved-state-page.md — страница управления.
- @docs/modules/pull/sending/lifecycle.md — момент отправки.
