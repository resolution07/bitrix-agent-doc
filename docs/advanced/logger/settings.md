---
title: "Настройка логгеров в .settings.php"
description: "Секция loggers в .settings.php: constructor, level и formatter, логирование HttpClient, exception_handling и идентификаторы фабрики."
ai_summary: "Логгеры конфигурируются в секции loggers файла .settings.php. Каждый логгер задает constructor, level и formatter. Замыкание constructor размещают в .settings_extra.php. Секция управляет только PSR-3 логгерами, а фатальные ошибки настраиваются в exception_handling."
tags: [bitrix, logger, settings, httpclient, configuration, psr3]
---

# Настройка логгеров в .settings.php

## Описание

В файле `/bitrix/.settings.php` логгеры настраивают в секции `loggers`. Синтаксис похож на настройку `ServiceLocator`, но вместо реестра объектов в секции конфигурируют фабрику логгеров.

Каждый логгер может содержать:

- `constructor` — функцию, которая создает экземпляр логгера.
- `level` — минимальный уровень логирования.
- `formatter` — идентификатор форматтера из секции `services`.

В замыкание `constructor` передают дополнительные параметры через второй аргумент вызова фабрики. Они позволяют адаптировать логирование под конкретный объект. Например, включить отладку или передать URL запроса:

```php
\Bitrix\Main\Diag\Logger::create('logger.id', [$this]);
```

Если в настройках используется замыкание `constructor`, его размещают в файле `.settings_extra.php`. Этот файл не перезаписывается при сохранении настроек через административную панель или API.

## Границы

- Покрывает: секцию `loggers` в `.settings.php` — `constructor`, `level`, `formatter`, идентификаторы `main.HttpClient`, `main.GeoIpManager`, `main.Default`, `.settings_extra.php` и `exception_handling`.
- Не покрывает: классы логгеров и уровни важности, форматирование сообщений.
- Смежное — `@docs/advanced/logger/integration.md`, `@docs/advanced/logger/formatters.md`, `@docs/advanced/http-client/transport-and-events.md`.

## Как выбрать

- Нужны PSR-3 логи приложения — секция `loggers`.
- Нужны фатальные ошибки и необработанные исключения — секция `exception_handling`.

## Параметры

Классы с поддержкой фабрики логгеров:

- `\Bitrix\Main\Web\HttpClient` — идентификатор `main.HttpClient`, параметры `DebugInterface $debug` и `RequestInterface $request`.
- `\Bitrix\Main\Service\GeoIp\Manager` — идентификатор `main.GeoIpManager`, параметров нет.
- `AddMessage2Log` — идентификатор `main.Default`, параметры `LOG_FILENAME`, `$showArgs`.

## Пример

Общая настройка с форматтером:

```php
return [
    'services' => [
        'value' => [
            'formatter.Arguments' => [
                'className' => '\Bitrix\Main\Diag\LogFormatter',
                'constructorParams' => [true],
            ],
        ],
        'readonly' => true,
    ],
    'loggers' => [
        'value' => [
            'main.HttpClient' => [
                'constructor' => function (\Bitrix\Main\Web\Http\DebugInterface $debug, \Psr\Http\Message\RequestInterface $request)
                {
                    $debug->setDebugLevel(\Bitrix\Main\Web\HttpDebug::ALL);
                    return new \Bitrix\Main\Diag\FileLogger('/var/log/php/http.log');
                },
                'level' => \Psr\Log\LogLevel::DEBUG,
                'formatter' => 'formatter.Arguments',
            ],
        ],
        'readonly' => true,
    ],
];
```

Логирование каждого HTTP-запроса в отдельный файл:

```php
return [
    // ...
    'loggers' => [
        'value' => [
            'main.HttpClient' => [
                'constructor' => function (\Bitrix\Main\Web\Http\DebugInterface $debug, \Psr\Http\Message\RequestInterface $request)
                {
                    // Включаем полную отладку HTTP-клиента
                    $debug->setDebugLevel(\Bitrix\Main\Web\HttpDebug::ALL);
                    // Генерируем уникальное имя файла на основе хеша объекта запроса
                    // Создаем отдельный файловый логгер для текущего запроса
                    return new \Bitrix\Main\Diag\FileLogger('/var/log/php/httplog' . spl_object_hash($request) . '.txt');
                },
                // Записываем все сообщения уровня DEBUG и выше
                'level' => \Psr\Log\LogLevel::DEBUG,
            ],
        ],
    ],
    // ...
];
```

## Антипаттерны

### ❌ Ожидание, что `loggers` перехватит фатальные ошибки
**Почему плохо:** секция `loggers` управляет только PSR-3-совместимыми логгерами; необработанные исключения и фатальные ошибки туда не попадают.
**Как надо:** настраивать логирование фатальных ошибок в секции `exception_handling` (параметр `log`).

### ❌ Замыкание `constructor` прямо в `.settings.php`
**Почему плохо:** при сохранении настроек через админку или API файл перезаписывается, и замыкание теряется.
**Как надо:** размещать замыкание в `.settings_extra.php`, который не перезаписывается.

## Чек-лист

- [ ] Замыкание `constructor` лежит в `.settings_extra.php`, а не в `.settings.php`?
- [ ] Для фатальных ошибок настроена секция `exception_handling`?
- [ ] Уровень логгера задан через `level` и константы `LogLevel::*`?
- [ ] Идентификатор логгера соответствует классу: `main.HttpClient`, `main.GeoIpManager` или `main.Default`?
- [ ] Форматтер подключен по идентификатору из секции `services`?

## Связанные разделы

- @docs/advanced/logger/integration.md — внедрение логгера в класс.
- @docs/advanced/logger/formatters.md — форматтеры сообщений.
- @docs/advanced/http-client/transport-and-events.md — логирование HTTP-клиента.
