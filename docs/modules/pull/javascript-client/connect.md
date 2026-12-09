---
title: "Подключение JavaScript-клиента"
description: "Загрузка pull.client, проверка BX.PULL и условия автоматического запуска клиента на странице публичной части."
ai_summary: "Клиент подключают через Extension::load('pull.client') или зависимость расширения. Клиент запускается при ненулевом ID пользователя и разрешении Pull в разделе. BX_PULL_SKIP_INIT и AJAX_CALL=Y запрещают автозапуск."
tags: [bitrix, pull, javascript, pullclient, initialization]
---

# Подключение JavaScript-клиента

## Описание

Клиент Push and Pull получает команды сервера и передает их JavaScript-обработчикам. Обработчик может изменить текст, обновить счетчик или запросить данные без перезагрузки страницы.

В PHP-шаблоне после загрузки окружения Bitrix проверьте модуль и подключите расширение:

```php
if (\Bitrix\Main\Loader::includeModule('pull'))
{
    \Bitrix\Main\UI\Extension::load('pull.client');
}
```

Для собственного JS-расширения можно указать `pull.client` в зависимостях.

На подготовленной странице используйте экземпляр `BX.PULL`. Выполняйте код после загрузки библиотеки и создания элементов страницы: один клиент обслуживает обработчики разных блоков интерфейса.

На обычной странице публичной части расширение создает экземпляр клиента. Метод `CPullOptions::OnEpilog()` добавляет его запуск при загрузке окна. Для запуска нужны ненулевой идентификатор пользователя и разрешение использовать Pull в текущем разделе. Константа `BX_PULL_SKIP_INIT` и параметр запроса `AJAX_CALL = 'Y'` запрещают автоматический запуск.

Обработчик `OnGetDependentModule` объявляет использование Pull в публичной части, а `/bitrix/footer.php` завершает обработку страницы. Одного вызова `Extension::load()` в произвольном AJAX-фрагменте недостаточно для автоматического запуска клиента.

## Границы

- Покрывает: `Extension::load('pull.client')`, экземпляр `BX.PULL`, условия автозапуска, `BX_PULL_SKIP_INIT` и `AJAX_CALL=Y`.
- Не покрывает: регистрацию обработчиков команд и диагностику клиента.
- Регистрация обработчиков — `@docs/modules/pull/javascript-client/subscribe.md`; диагностика — `@docs/modules/pull/maintenance/browser-debug.md`.

## Как выбрать

- Клиент нужен на странице с шаблоном — `Extension::load('pull.client')` в PHP.
- Клиент нужен внутри собственного расширения — `pull.client` в зависимостях расширения.

## Параметры

- `Extension::load('pull.client')` — подключение клиентской библиотеки.
- `BX.PULL` — экземпляр клиента.
- `BX_PULL_SKIP_INIT` — запрет автоматического запуска.
- `AJAX_CALL = 'Y'` — запрос, при котором клиент не запускается автоматически.
- `OnGetDependentModule` — объявление зависимости модуля.

## Пример

```php
// Объявляем использование Push and Pull в публичной части
AddEventHandler('pull', 'OnGetDependentModule', static function () {
    return [
        'MODULE_ID' => 'example.reports',
        'USE' => ['PUBLIC_SECTION'],
    ];
});
```

```php
use Bitrix\Main\Loader;
use Bitrix\Main\UI\Extension;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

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
    // Подключаем клиент для получения команд в браузере
    Extension::load('pull.client');
}
```

## Антипаттерны

### ❌ Расчет на автозапуск из AJAX-фрагмента
```php
// ПЛОХО: запрос AJAX_CALL=Y не запускает клиент автоматически
\Bitrix\Main\UI\Extension::load('pull.client');
```
**Почему плохо:** для автоматического запуска нужны штатные пролог и эпилог страницы, а также разрешение Pull в разделе.
**Как надо:** подключать клиент на странице с `/bitrix/header.php` и `/bitrix/footer.php` и объявлять зависимость.

### ❌ Проверка только загрузки расширения
**Почему плохо:** наличие `subscribe` не означает, что соединение установлено.
**Как надо:** проверять `BX.PULL` и состояние подключения, а также ошибки в *Console* и *Network*.

## Чек-лист

- [ ] Модуль `pull` проверен через `Loader::includeModule()` перед загрузкой расширения?
- [ ] Клиент подключается на странице с `/bitrix/header.php` и `/bitrix/footer.php`?
- [ ] Зависимость объявлена через `OnGetDependentModule` с `PUBLIC_SECTION`?
- [ ] Код работает после загрузки библиотеки и создания элементов страницы?
- [ ] Для AJAX-фрагмента не ожидается автозапуск клиента?

## Связанные разделы

- @docs/modules/pull/javascript-client/subscribe.md — регистрация обработчиков.
- @docs/modules/pull/maintenance/browser-debug.md — диагностика клиента.
