---
title: "Форматирование сообщений логов"
description: "LogFormatter и LogFormatterInterface: плейсхолдеры date, host, exception, trace, delimiter и JSON Lines форматтер."
ai_summary: "Логгер может использовать собственный форматтер, реализующий LogFormatterInterface. Стандартный LogFormatter подставляет значения из context в плейсхолдеры {date}, {host}, {exception}, {trace}, {delimiter}. JsonLinesFormatter выводит context в формате JSON Lines."
tags: [bitrix, logger, logformatter, jsonlines, logging, psr3]
---

# Форматирование сообщений логов

## Описание

Логгер может использовать собственный форматтер. По умолчанию применяется `\Bitrix\Main\Diag\LogFormatter`, который реализует интерфейс `\Bitrix\Main\Diag\LogFormatterInterface`.

```php
interface LogFormatterInterface
{
    public function format($message, array $context = []): string;
}
```

Форматтер преобразует сообщение и контекст в строку для записи.

## Границы

- Покрывает: `\Bitrix\Main\Diag\LogFormatter`, `LogFormatterInterface`, плейсхолдеры `{date}`, `{host}`, `{exception}`, `{trace}`, `{delimiter}`, `JsonLinesFormatter` с версии 25.300.0.
- Не покрывает: встроенные логгеры и уровни, настройку секции `loggers`.
- Смежное — `@docs/advanced/logger/overview-and-loggers.md`, `@docs/advanced/logger/settings.md`.

## Как выбрать

- Нужен человекочитаемый лог — `LogFormatter` с плейсхолдерами.
- Нужен машинный разбор логов — `JsonLinesFormatter`.

## Параметры

Конструктор форматтера принимает параметры:

- `$showArguments = false` — показывать ли аргументы в стеке вызовов.
- `$argMaxChars = 30` — максимальная длина аргумента.

Форматтер обрабатывает плейсхолдеры:

- `{date}` — текущее время.
- `{host}` — HTTP-хост.
- `{exception}` — объект исключения `\Throwable`.
- `{trace}` — стек вызовов.
- `{delimiter}` — разделитель сообщений.

Плейсхолдеры `{date}`, `{host}`, `{delimiter}` подставляются автоматически, в `$context` их можно не передавать.

Форматтер `\Bitrix\Main\Diag\JsonLinesFormatter` доступен с версии 25.300.0. Он игнорирует текст сообщения и выводит `$context` в формате JSON Lines — по одной записи на строку.

## Пример

Подключение форматтера, который показывает аргументы функций в стеке вызовов:

```php
use Bitrix\Main\Diag\FileLogger;
use Bitrix\Main\Diag\LogFormatter;

$logger = new FileLogger(LOG_FILENAME, 0);

$showArguments = true;
$formatter = new LogFormatter($showArguments);

$logger->setFormatter($formatter);
```

Запись сообщения с датой, хостом и стеком вызовов:

```php
use Bitrix\Main\Diag;

$logger->debug(
    "{date} - {host}\n{trace}{delimiter}\n",
    [
        'trace' => Diag\Helper::getBackTrace(6, DEBUG_BACKTRACE_IGNORE_ARGS, 3)
    ]
);
```

Вспомогательный метод `getBackTrace` возвращает значение `trace`. Форматтер корректно обрабатывает строки, массивы и объекты.

## Антипаттерны

### ❌ Ручная конкатенация контекста в сообщение
```php
// ПЛОХО
$logger->error('User ' . $userId . ' not found in ' . $file);
```
**Почему плохо:** теряются структурированные данные контекста, усложняется поиск и фильтрация по логам.
**Как надо:** передавать плейсхолдеры и контекст: `$logger->error('User {userId} not found', ['userId' => $userId])`.

## Чек-лист

- [ ] Сообщения передают контекст через плейсхолдеры, а не конкатенацию?
- [ ] `{date}`, `{host}` и `{delimiter}` не дублируются в `$context`?
- [ ] Форматтер подключен через `setFormatter()` или секцию `loggers`?
- [ ] `JsonLinesFormatter` используется только на версии 25.300.0 и выше?

## Связанные разделы

- @docs/advanced/logger/overview-and-loggers.md — встроенные логгеры.
- @docs/advanced/logger/settings.md — настройка форматтеров в `.settings.php`.
