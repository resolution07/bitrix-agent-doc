---
title: "HTTP-клиент: настройка параметров по умолчанию"
description: "Параметры Bitrix\\Main\\Web\\HttpClient в .settings.php: таймауты, редиректы, прокси, сжатие, cURL и ограничение тела ответа."
ai_summary: "HTTP-клиент \\Bitrix\\Main\\Web\\HttpClient настраивается через секцию http_client_options в .settings.php. Параметры задают таймауты, редиректы, прокси, сжатие, cURL и лимит тела ответа. Часть опций, отмеченных *, работает только в legacy-режиме."
tags: [bitrix, httpclient, d7, configuration, http]
---

# HTTP-клиент: настройка параметров по умолчанию

## Описание

В ядре Bitrix Framework есть встроенный HTTP-клиент, который отправляет запросы к внешним сервисам. Это класс `\Bitrix\Main\Web\HttpClient`. Он поддерживает два режима работы: упрощенный legacy и стандартный PSR-18.

Используйте legacy-режим, чтобы получить данные с сайта, отправить форму или скачать файл.

Используйте PSR-18, если нужен полный контроль над запросом, совместимость со сторонними библиотеками или доступ к расширенным возможностям клиента, например, асинхронным вызовам.

Задайте значения по умолчанию в файле `/bitrix/.settings.php`, чтобы не передавать параметры при каждом создании клиента. Настройки работают для всех запросов через `HttpClient` и применяются к legacy-методам и к PSR-18.

## Границы

- Покрывает: секцию `http_client_options` в `.settings.php` — таймауты, редиректы, прокси, сжатие, cURL, `bodyLengthMax`, `debugLevel`; проверку через `Configuration::getValue()`.
- Не покрывает: методы legacy-режима, запросы PSR-18 и асинхронные вызовы.
- Смежное — `@docs/advanced/http-client/legacy-mode.md`, `@docs/advanced/http-client/psr18-mode.md`, `@docs/advanced/http-client/async-requests.md`.

## Как выбрать

- Нужно получить данные, отправить форму или скачать файл — legacy-режим.
- Нужен полный контроль над запросом или совместимость со сторонними библиотеками — PSR-18.
- Нужны асинхронные вызовы — PSR-18 с `sendAsyncRequest()`.

## Параметры

В файл `.settings.php` можно передать те же параметры, что и в конструктор класса `HttpClient`. Параметры, которые работают только в legacy-режиме, отмечены `*`.

- `redirect*` — следовать редиректам. По умолчанию `true`.
- `redirectMax*` — максимальное число редиректов. По умолчанию `5`.
- `waitResponse` — ожидать ответ или отключаться сразу после чтения заголовков. По умолчанию `true`.
- `socketTimeout` — таймаут установки соединения в секундах. По умолчанию `30`.
- `streamTimeout` — таймаут ожидания данных от сервера. По умолчанию `60` при `waitResponse = true` и `1` при `false`.
- `compress` — принимать сжатый gzip-ответ. По умолчанию `false`.
- `version*` — версия HTTP-протокола, `1.0` или `1.1`. По умолчанию `1.1`.
- `charset` — кодировка для тела POST- и PUT-запросов.
- `useCurl` — использовать библиотеку cURL вместо сокетов.
- `curlLogFile` — полный путь к файлу лога cURL.
- `proxyHost`, `proxyPort`, `proxyUser`, `proxyPassword` — параметры прокси.
- `disableSslVerification` — отключить проверку SSL-сертификата.
- `privateIp` — разрешить запросы к частным IP-адресам. По умолчанию `true`.
- `bodyLengthMax` — ограничить максимальный размер тела ответа. По умолчанию `0` — без ограничений.
- `debugLevel` — уровень детализации отладки, константы `HttpDebug::*`.
- `headers*`, `cookies*` — заголовки и cookies по умолчанию.

## Пример

```php
return [
    // ...
    "http_client_options" => [
        "value" => [
            "redirect" => true,
            "redirectMax" => 10,
            "version" => "1.1",
            "socketTimeout" => 20,
            "streamTimeout" => 20,
            "useCurl" => true,
        ],
        "readonly" => false,
    ]
    // ...
];
```

Проверить текущие настройки можно с помощью метода `Configuration::getValue()`:

```php
use Bitrix\Main\Config\Configuration;

print_r(Configuration::getValue('http_client_options'));
```

## Чек-лист

- [ ] Повторяющиеся параметры заданы в `http_client_options`, а не в каждом конструкторе?
- [ ] Таймауты `socketTimeout` и `streamTimeout` заданы осознанно?
- [ ] `bodyLengthMax` ограничивает тело ответа там, где ответ может быть большим?
- [ ] Настройки проверены через `Configuration::getValue('http_client_options')`?

## Связанные разделы

- @docs/advanced/http-client/legacy-mode.md — методы `get()`, `post()`, `download()`.
- @docs/advanced/http-client/psr18-mode.md — запросы по стандарту PSR-18.
- @docs/advanced/http-client/async-requests.md — асинхронные запросы.
