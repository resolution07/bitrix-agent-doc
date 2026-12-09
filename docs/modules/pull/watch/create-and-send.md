---
title: "Создание подписки и отправка наблюдателям"
description: "Страница watch.php: проверка доступа, CPullWatch::Add, AddToStack, skip_users и получение списка наблюдателей."
ai_summary: "Страница проверяет доступ и сессию, создает или удаляет подписку, отправляет команду AddToStack. Тег формируется на сервере. GetUserList возвращает строки, требующие приведения к int. AddToStack возвращает true даже без наблюдателей."
tags: [bitrix, pull, watch, cpullwatch, addtostack, watchlist]
---

# Создание подписки и отправка наблюдателям

## Описание

Страница `/local/pull-demo/watch.php` получает идентификатор пользователя из сессии, а тег формирует на сервере. Через форму можно выбрать только действие; отправка формы перезагружает страницу.

Пример решает три задачи: проверяет доступ к отчету и сессию перед изменением подписки, создает или удаляет подписку и отправляет команду наблюдателям, показывает форму и включает автопродление для подписанного пользователя.

`CPullWatch::Add($userId, $tag, $immediate)` принимает необязательный флаг `$immediate` (по умолчанию `false`). При добавлении новой записи `true` запускает запись сразу; повторный вызов для существующей подписки может отложить обновление до завершения запроса. Метод возвращает `false` при нулевом пользователе или пустом теге. Результат `true` не подтверждает ни подключение браузера, ни доставку.

`CPullWatch::AddToStack($tag, $parameters)` выбирает подписанных пользователей и передает им команду. В `$tag` можно передать непустую строку, кроме `'0'`, или непустой массив тегов; для массива получатели объединяются без повторов. Поле `skip_users` исключает пользователей из этой отправки, но не удаляет подписку. Метод возвращает `false` для пустого тега и `true` даже при отсутствии наблюдателей.

`CPullWatch::GetUserList($tag)` возвращает идентификаторы строками — приводите их к `int` для строгого сравнения.

## Границы

- Покрывает: страницу наблюдения — проверку доступа, `CPullWatch::Add`, `Delete`, `AddToStack`, `skip_users`, `GetUserList`.
- Не покрывает: продление и удаление подписки, проверку жизненного цикла.
- Продление — `@docs/modules/pull/watch/renew-and-stop.md`; проверка — `@docs/modules/pull/watch/verify.md`.

## Как выбрать

- Команда одному тегу — строка в `$tag`; нескольким — массив тегов с объединением получателей.
- Нужно исключить часть наблюдателей — `skip_users`, подписку при этом не удаляют.
- Новая подписка должна записаться сразу — флаг `$immediate = true`.

## Параметры

- `$userId` — идентификатор пользователя из сессии.
- `$tag` — тег вида `example.reports.report.42`.
- `$immediate` — немедленная запись новой подписки.
- `skip_users` — массив исключаемых получателей.
- `$parameters` — `module_id`, `command`, `params`.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\Main\UI\Extension;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

$APPLICATION->SetTitle('Наблюдение за отчетом 42');

// Задаем учебное правило доступа и тег на сервере
$allowedUserIds = [101, 102];
$reportId = 42;
$tag = 'example.reports.report.' . $reportId;
$userId = (int)$USER->GetID();

if (!$USER->IsAuthorized())
{
    echo '<p>Войдите на сайт и откройте страницу повторно.</p>';
}
elseif (!Loader::includeModule('pull'))
{
    echo '<p>Не удалось подключить модуль pull.</p>';
}
else
{
    $canRead = in_array($userId, $allowedUserIds, true);
    $startAccepted = false;

    // GET показывает форму, POST меняет наблюдение или отправляет команду
    if ($_SERVER['REQUEST_METHOD'] === 'POST')
    {
        if (!check_bitrix_sessid())
        {
            echo '<p>Проверка сессии не пройдена. Обновите страницу.</p>';
        }
        else
        {
            $action = $_POST['action'] ?? '';

            // Пользователь может удалить свою подписку и после потери доступа
            if ($action === 'stop')
            {
                \CPullWatch::Delete($userId, $tag);
                echo '<p>Серверная подписка удалена.</p>';
            }
            elseif (!$canRead)
            {
                echo '<p>Нет доступа к отчету 42.</p>';
            }
            elseif ($action === 'start')
            {
                $startAccepted = \CPullWatch::Add($userId, $tag, true);
                echo $startAccepted
                    ? '<p>Вызов создания подписки выполнен.</p>'
                    : '<p>Не удалось добавить подписку.</p>';
            }
            elseif ($action === 'send')
            {
                // Исключаем наблюдателей, которые потеряли доступ
                foreach (\CPullWatch::GetUserList($tag) as $watcherId)
                {
                    if (!in_array((int)$watcherId, $allowedUserIds, true))
                    {
                        \CPullWatch::Delete((int)$watcherId, $tag);
                    }
                }

                \CPullWatch::AddToStack($tag, [
                    'module_id' => 'example.reports',
                    'command' => 'reportReady',
                    'params' => [
                        'reportId' => $reportId,
                        'text' => 'Отчет 42 готов.',
                    ],
                ]);

                echo '<p>Вызов отправки выполнен. Проверьте получателей.</p>';
            }
        }
    }

    if (!$canRead)
    {
        echo '<p>Наблюдение и отправка недоступны для этой учетной записи.</p>';
    }

    Extension::load('pull.client');
    ?>
    <p>Текущий пользователь: <?= $userId ?></p>
    <form method="post" action="/local/pull-demo/watch.php">
        <?= bitrix_sessid_post() ?>
        <?php if ($canRead): ?>
            <button type="submit" name="action" value="start">Начать наблюдение</button>
            <button type="submit" name="action" value="send">Отправить команду</button>
        <?php endif; ?>
        <button type="submit" name="action" value="stop">Прекратить наблюдение</button>
    </form>
    <p><a href="/local/pull-demo/watch.php">Проверить подписку</a></p>
    <p>
        <a href="/local/pull-demo/index.php" target="_blank" rel="noopener">
            Открыть страницу получателя
        </a>
    </p>
    <?php

    // Определяем наблюдение для текущего пользователя после обработки формы
    $isWatching = false;
    if ($canRead)
    {
        $watcherIds = array_map('intval', \CPullWatch::GetUserList($tag));
        $isWatching = in_array($userId, $watcherIds, true);
    }

    // При открытии страницы продлеваем только существующую подписку
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $isWatching)
    {
        $extended = \CPullWatch::Extend($userId, [$tag]);
        $isWatching = $extended[$tag] ?? false;
    }

    // Подтверждаем серверную запись отдельным GET после завершения изменений
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $canRead)
    {
        echo $isWatching
            ? '<p>Вы есть в списке наблюдателей.</p>'
            : '<p>Вас нет в списке наблюдателей.</p>';
    }

    // Включаем продление и после GET, и после POST с действующей подпиской
    if ($canRead && ($isWatching || $startAccepted))
    {
        ?>
        <p id="watch-client-status">Подготовка автопродления...</p>
        <script>
        BX.ready(function () {
            const status = document.getElementById('watch-client-status');
            if (!BX.PULL || typeof BX.PULL.extendWatch !== 'function')
            {
                status.textContent = 'Клиент недоступен. Автопродление не включено.';
                return;
            }

            BX.PULL.extendWatch('example.reports.report.42', true);
            status.textContent = 'Тег добавлен в очередь автопродления.';
        });
        </script>
        <?php
    }
}

// Даем модулю завершить запись подписок и отправку команд
require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php';
```

## Антипаттерны

### ❌ Произвольный тег из запроса
```php
// ПЛОХО: подписка на чужой объект
\CPullWatch::Add($userId, $_GET['tag']);
```
**Почему плохо:** приложение не проверяет, какой объект обозначает тег, и пользователь может подписаться на закрытые данные.
**Как надо:** формировать тег на сервере и проверять доступ до подписки.

### ❌ Проверка `AddToStack()` как подтверждения доставки
```php
// ПЛОХО: true возвращается и без наблюдателей
$sent = \CPullWatch::AddToStack($tag, $command);
if ($sent) { echo 'Доставлено'; }
```
**Почему плохо:** метод не передает результат внутреннего добавления события.
**Как надо:** проверять счетчики на страницах получателей.

### ❌ Строгое сравнение `GetUserList()` с числом без приведения
**Почему плохо:** метод возвращает строки, и `in_array($userId, $ids, true)` не найдет совпадение.
**Как надо:** применять `array_map('intval', ...)`.

## Чек-лист

- [ ] Тег формируется на сервере, а не берется из `$_GET` или `$_POST`?
- [ ] Права на объект и `check_bitrix_sessid()` проверены до изменения подписки?
- [ ] Идентификаторы из `GetUserList()` приводятся к `int`?
- [ ] `AddToStack()` не считается подтверждением доставки?
- [ ] `skip_users` используется вместо удаления подписки?

## Связанные разделы

- @docs/modules/pull/watch/renew-and-stop.md — продление и удаление.
- @docs/modules/pull/watch/verify.md — проверка жизненного цикла.
