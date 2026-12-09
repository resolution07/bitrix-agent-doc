---
title: "Кеш, HTTP-клиент и логгеры"
description: "Секции cache с Redis, http_client_options с таймаутами и прокси, loggers с PSR-3 логгерами и уровнями логирования в Bitrix."
ai_summary: "cache задает механизм кеширования: class_name и параметры подключения, например Redis. http_client_options описывает таймауты, прокси, SSL и отладку HttpClient. loggers регистрирует PSR-3 логгеры с классом, параметрами конструктора и уровнем."
tags: [bitrix, settings, cache, redis, http-client, loggers]
---

# Кеш, HTTP-клиент и логгеры

## Описание

**Кеширование.** В секции `cache` указываются механизм кеширования и его параметры: тип кеша, время жизни и другие. Пример настройки для Redis: `type.class_name` — `\Bitrix\Main\Data\CacheEngineRedis`, `type.extension` — требуемое расширение PHP, блок `redis` — адрес и порт сервера, `sid` — уникальный идентификатор сайта для разделения кеша.

**HTTP-клиент.** Секция `http_client_options` задает параметры по умолчанию для класса `Bitrix\Main\Web\HttpClient`: таймауты, прокси, редиректы. С версии главного модуля 23.0.0 `HttpClient` поддерживает стандарт PSR-18, а также работает в режиме обратной совместимости с очередями асинхронных запросов и библиотекой cURL. Параметры, отмеченные звездочкой, работают только в режиме обратной совместимости: `redirect`, `redirectMax`, `version`, `cookies`, `headers`. Для новых проектов рекомендуется режим PSR-18.

Основные параметры: `waitResponse`, `socketTimeout`, `streamTimeout`, `proxyHost`, `proxyPort`, `proxyUser`, `proxyPassword`, `disableSslVerification`, `privateIp`, `compress`, `charset`, `bodyLengthMax`, `responseBuilder`, `sendEvents`, `debugLevel`, `useCurl`, `curlLogFile`.

**Логгеры.** Секция `loggers` регистрирует логгеры с интерфейсом PSR-3. Для каждого указывают `className`, `constructorParams`, `level` и опционально `formatter` — идентификатор форматтера из сервис-локатора.

## Границы

- Покрывает: секции `cache`, `http_client_options` и `loggers` в `.settings.php`.
- Не покрывает: API кеширования и настройку HTTP-клиента в коде.
- Смежное — `@docs/performance/caching/overview.md`; `@docs/advanced/http-client/configuration.md`.

## Как выбрать

- Новый проект — режим PSR-18; совместимость с очередями и cURL — режим обратной совместимости.
- Нужна диагностика HTTP-запросов — включить `debugLevel`; обычная работа — отладку выключить.

## Параметры

- `cache.value.type.class_name` / `extension` — движок кеша.
- `cache.value.redis.host` / `port` — параметры Redis.
- `cache.value.sid` — идентификатор сайта для разделения кеша.
- `http_client_options.value.socketTimeout` / `streamTimeout` — таймауты.
- `http_client_options.value.proxyHost` / `proxyPort` — прокси.
- `loggers.value.<id>.className` / `constructorParams` / `level`.
- `loggers.value.<id>.formatter` — форматтер из сервис-локатора.

## Пример

```php
'cache' => [
    'value' => [
        'type' => [ // Настройки типа кеширования
            'class_name' => '\\Bitrix\\Main\\Data\\CacheEngineRedis', // Использовать Redis
            'extension' => 'redis' // Требуемое расширение PHP
        ],
        'redis' => [ // Параметры подключения к Redis
            'host' => '127.0.0.1', // Адрес сервера
            'port' => '6379', // Порт сервера
        ],
        'sid' => $_SERVER["DOCUMENT_ROOT"]."#01" // Уникальный идентификатор сайта для разделения кеша
    ],
],
```

```php
'loggers' => [
    'value' => [
        // Регистрация логгера для HTTP-клиента
        'main.HttpClient' => [
            'className' => '\\Bitrix\\Main\\Diag\\FileLogger',
            'constructorParams' => ['/home/bitrix/www/log.txt'],
            'level' => \Psr\Log\LogLevel::DEBUG,
            'formatter' => 'formatter.Arguments',
        ],
    ],
    'readonly' => true,
],
```

## Антипаттерны

### ❌ Одинаковый `sid` для нескольких сайтов на одном Redis
**Почему плохо:** сайты перезаписывают кеш друг друга, и на страницах появляются чужие данные.
**Как надо:** задавать уникальный `sid` для каждой установки или сайта.

### ❌ `disableSslVerification => true` на боевом сайте
**Почему плохо:** отключается проверка сертификата, и HTTPS-соединение можно перехватить.
**Как надо:** держать проверку включенной и устранять проблему с сертификатом.

## Исключения и legacy

- Параметры `redirect`, `redirectMax`, `version`, `cookies`, `headers` работают только в режиме обратной совместимости; для новых проектов — PSR-18.

## Чек-лист

- [ ] `sid` уникален для каждой установки на общем Redis?
- [ ] `disableSslVerification` не включен на боевом сайте?
- [ ] Параметры со звездочкой используются только в режиме обратной совместимости?
- [ ] Логгеры зарегистрированы с `className`, `constructorParams` и `level`?
- [ ] `formatter` указывает на сервис из сервис-локатора?

## Связанные разделы

- @docs/performance/caching/overview.md — обзор кеширования.
- @docs/advanced/http-client/configuration.md — настройка HTTP-клиента.
- @docs/advanced/debug/debug-class.md — отладка запросов.
