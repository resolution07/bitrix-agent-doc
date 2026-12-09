---
title: "Логгеры Bitrix: PSR-3 и встроенные классы"
description: "Система логирования Bitrix по PSR-3: Logger, FileLogger, SysLogger и EventLogger, уровни важности и примеры записи сообщений."
ai_summary: "Bitrix Framework пишет события и ошибки через логгеры по стандарту PSR-3. Доступны базовый Logger, FileLogger с ротацией, SysLogger для системного журнала и EventLogger для таблицы b_event_log. Уровни задаются константами Psr\\Log\\LogLevel."
tags: [bitrix, logger, psr3, logging, filelogger, eventlogger]
---

# Логгеры Bitrix: PSR-3 и встроенные классы

## Описание

Bitrix Framework записывает события, ошибки и отладочную информацию с помощью логгеров. Система логирования следует общепринятому стандарту PSR-3.

Bitrix Framework предоставляет четыре логгера:

- `\Bitrix\Main\Diag\Logger` — базовый класс для других логгеров.
- `\Bitrix\Main\Diag\FileLogger` — записывает сообщения в файл.
- `\Bitrix\Main\Diag\SysLogger` — отправляет сообщения в системный журнал.
- `\Bitrix\Main\Diag\EventLogger` — записывает лог в таблицу `b_event_log`.

Все логгеры используют форматтер `\Bitrix\Main\Diag\LogFormatter`, который выполняет замены плейсхолдеров по стандарту PSR-3.

Интерфейс `\Psr\Log\LoggerInterface` определяет методы для записи сообщений на восьми уровнях важности. Уровни задаются константами `\Psr\Log\LogLevel::*` — от `emergency` до `debug`.

Сообщение может содержать плейсхолдеры вида `{ключ}`. Их значения берутся из массива `$context`. Если объект принимает логгер, он реализует интерфейс `\Psr\Log\LoggerAwareInterface`.

В Bitrix Framework логгеры расширяют PSR-3 и позволяют задавать минимальный уровень логирования и назначать собственный форматтер.

## Границы

- Покрывает: логгеры `Logger`, `FileLogger`, `SysLogger`, `EventLogger`, уровни `Psr\Log\LogLevel::*`, плейсхолдеры `{ключ}` и параметры конструкторов.
- Не покрывает: форматирование сообщений, настройку `loggers` в `.settings.php`, внедрение в класс.
- Смежное — `@docs/advanced/logger/formatters.md`, `@docs/advanced/logger/integration.md`, `@docs/advanced/logger/settings.md`.

## Как выбрать

- Сообщения нужны в файле — `FileLogger`.
- Нужен системный журнал — `SysLogger`.
- Нужна запись в таблицу `b_event_log` — `EventLogger`.

## Параметры

- `FileLogger($logFile, $maxLogSize)` — файловый логгер. При превышении `$maxLogSize` выполняется однократная ротация; по умолчанию 1 Мб, `0` отключает ротацию.
- `setLevel($level)` — минимальный уровень логирования.
- `SysLogger($ident, $option, $facility)` — параметры для `openlog`.
- `EventLogger($module, $type, $callback)` — модуль, тип события и callback для полей таблицы.

## Пример

Файловый логгер:

```php
use Bitrix\Main\Diag\FileLogger;
use Psr\Log\LogLevel;

$logPath = '/var/log/php/bitrix.log';
$maxLogSize = 0;

$logger = new FileLogger($logPath, $maxLogSize);
$logger->setLevel(LogLevel::ERROR);

// запишет в лог
$logger->error($message, $context);
// не запишет в лог
$logger->debug($message, $context);
```

Syslog:

```php
use Bitrix\Main\Diag\SysLogger;

$facility = LOG_USER;

$logger = new SysLogger('Bitrix WAF', LOG_ODELAY, $facility);
$logger->warning($message);
```

EventLogger:

```php
use Bitrix\Main\Diag;

$callback = function (array $context)
{
    return [
        'ITEM_ID' => $context['USER_ID'] ?? '',
    ];
};

$logger = new Diag\EventLogger('main', 'TEST', $callback);

$logger->error('Error creating user ID={USER_ID}.', ['USER_ID' => 100]);
```

Функция `AddMessage2Log`, класс `\Bitrix\Main\Diag\FileExceptionHandlerLog` и модуль Проактивная защита используют файловый логгер. В `/bitrix/.settings.php` можно задать логгер для `AddMessage2Log` и переопределить логгер для модуля Конвертер файлов по идентификатору `transformer.Default`.

## Антипаттерны

### ❌ Логи внутри `DOCUMENT_ROOT`
```php
// ПЛОХО
new FileLogger($_SERVER['DOCUMENT_ROOT'] . '/bitrix.log');
```
**Почему плохо:** файлы внутри корневого каталога сайта могут быть доступны по HTTP и раскрывать отладочные данные.
**Как надо:** хранить логи за пределами `DOCUMENT_ROOT`, например в `/var/log/php`, и дать пользователю PHP права на запись.

## Чек-лист

- [ ] Уровень логирования задан через `setLevel()` и константы `LogLevel::*`?
- [ ] Лог пишется вне `DOCUMENT_ROOT`?
- [ ] Для отключенного лога используется `NullLogger`, а не проверки?
- [ ] Плейсхолдеры заполняются из массива `$context`?
- [ ] `FileLogger` получает `$maxLogSize` или ротация осознанно отключена нулем?

## Связанные разделы

- @docs/advanced/logger/formatters.md — форматирование сообщений.
- @docs/advanced/logger/integration.md — подключение логгера к классу и DI.
- @docs/advanced/logger/settings.md — настройка в `.settings.php`.
