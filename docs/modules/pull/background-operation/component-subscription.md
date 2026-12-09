---
title: "Подписка в компоненте с кешем"
description: "Размещение CPullWatch::Add до StartResultCache, шаблон компонента и страница с кешированием разметки."
ai_summary: "Компонент проверяет права и подписывает пользователя до StartResultCache. В кеш попадает только общая разметка, а состояние, ID и CSRF-токен — нет. Подписка внутри блока кеша пропустит нового пользователя."
tags: [bitrix, pull, background, component, cache, cpullwatch]
---

# Подписка в компоненте с кешем

## Описание

Компонент проверяет права и подписывает текущего пользователя до обращения к кешу. В кеш попадает только общая разметка; состояние операции, идентификатор пользователя и CSRF-токен в кеш компонента не записываются.

`CPullWatch::Add` создает серверное наблюдение: первый аргумент — идентификатор пользователя, второй — тег. Тег задан в PHP и не поступает из запроса. До вызова компонент проверяет доступ именно к учебному отчету.

При попадании в кеш `StartResultCache` выводит сохраненную разметку и возвращает `false`. Если перенести подписку внутрь `if`, новый пользователь при попадании в кеш не пройдет этот участок кода.

Шаблон содержит одинаковые кнопки для обоих читателей. Разрешение на запуск браузер получает из API, а сервер повторно проверяет его при POST-запросе; блокировка кнопки не заменяет эту проверку. Не размещайте персональную подписку только в `template.php` или `result_modifier.php`: при попадании в кеш они не выполнят ее заново.

Страница компонента подключает `/bitrix/header.php` и `/bitrix/footer.php`, а параметры кеша задает при включении компонента.

## Границы

- Покрывает: подписку `CPullWatch::Add` до `StartResultCache`, кеширование только общей разметки и страницу компонента с `CACHE_TYPE` и `CACHE_TIME`.
- Не покрывает: контракт HTTP API, серверное хранилище состояния и проверку кеша при отключенном JavaScript.
- HTTP API — `@docs/modules/pull/background-operation/operation-api.md`; проверка кеша — `@docs/modules/pull/background-operation/verification.md`.

## Параметры

- `CPullWatch::Add($userId, PullReportDemo::TAG)` — подписка до кеша.
- `Extension::load('pull.client')` — клиентская библиотека.
- `$this->StartResultCache()` — проверка кеша разметки.
- `CACHE_TYPE`, `CACHE_TIME` — параметры компонента.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\Main\UI\Extension;

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

require_once $_SERVER['DOCUMENT_ROOT'] . '/local/php_interface/pull-report-demo.php';

if (!$USER->IsAuthorized() || !PullReportDemo::canRead((int)$USER->GetID()))
{
    ShowError('Нет доступа к отчету.');
    return;
}

if (!Loader::includeModule('pull'))
{
    ShowError('Модуль pull недоступен.');
    return;
}

// Эти действия нужны и при попадании в кеш компонента
CPullWatch::Add((int)$USER->GetID(), PullReportDemo::TAG);
Extension::load('pull.client');
$APPLICATION->AddHeadScript('/local/pull-demo/report-view.js');
$APPLICATION->AddHeadScript('/local/pull-demo/operation-view.js');

if ($this->StartResultCache())
{
    $this->IncludeComponentTemplate();
}
```

```php
<section id="report-operation">
    <h2>Отчет 42</h2>
    <p data-role="output" aria-live="polite"></p>
    <p data-role="status" aria-live="polite">Подготовка компонента...</p>
    <p data-role="launch" aria-live="polite"></p>
    <button type="button" data-role="start" disabled>Запустить новый расчет</button>
    <button type="button" data-role="open">Проверить состояние</button>
    <button type="button" data-role="close">Закрыть наблюдение</button>
</section>
<script>
BX.ready(function () {
    if (window.reportOperation)
    {
        window.reportOperation.destroy();
    }
    window.reportOperation = mountReportOperation(
        document.getElementById('report-operation')
    );
});
</script>
```

```php
<?php

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

$APPLICATION->SetTitle('Ожидание фонового отчета');
$APPLICATION->IncludeComponent('example:report.wait', '', [
    'CACHE_TYPE' => 'A',
    'CACHE_TIME' => 3600,
]);

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php';
```

## Антипаттерны

### ❌ Подписка внутри блока кеша
```php
// ПЛОХО: при попадании в кеш новый пользователь не подпишется
if ($this->StartResultCache())
{
    CPullWatch::Add((int)$USER->GetID(), PullReportDemo::TAG);
    $this->IncludeComponentTemplate();
}
```
**Почему плохо:** сохраненная разметка выводится без выполнения серверного кода, и наблюдение не создается.
**Как надо:** выполнять подписку и загрузку клиента до `StartResultCache()`.

### ❌ Персональные данные в кеше компонента
**Почему плохо:** другой пользователь получит состояние и CSRF-токен предыдущего.
**Как надо:** кешировать только общую разметку, а данные читать через API.

### ❌ Один глобальный экземпляр для нескольких отчетов
**Почему плохо:** второй компонент перезапишет `window.reportOperation`, и первый останется без управления.
**Как надо:** задавать каждому экземпляру отдельный контейнер и хранить `destroy` рядом с ним.

## Чек-лист

- [ ] `CPullWatch::Add` вызывается до `StartResultCache()`, а не внутри `if`?
- [ ] В кеш не попадают состояние операции, идентификатор пользователя и CSRF-токен?
- [ ] Тег подписки задан в PHP, а не приходит из запроса?
- [ ] Права на отчет проверяются до подписки и до обращения к кешу?
- [ ] Заблокированная кнопка запуска дополнена повторной проверкой права при POST?

## Связанные разделы

- @docs/modules/pull/background-operation/operation-api.md — HTTP API.
- @docs/modules/pull/background-operation/verification.md — проверка кеша.
