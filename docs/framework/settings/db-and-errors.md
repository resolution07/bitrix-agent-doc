---
title: "Соединение с БД и обработка ошибок"
description: "Секция connections с параметрами подключения, секция exception_handling: debug, маски типов ошибок, логирование в файл и собственный класс лога."
ai_summary: "connections описывает основное и дополнительные соединения с базой. exception_handling управляет выводом и логированием ошибок: debug, handled_errors_types, exception_errors_types, ignore_silence, assert и log. debug запрещен на боевом сервере."
tags: [bitrix, settings, database, exception-handling, logging]
---

# Соединение с БД и обработка ошибок

## Описание

Секция `connections` хранит параметры для подключения к основному и дополнительным источникам данных: хосты, логины, пароли и имена баз данных. Это обязательная секция файла `.settings.php`. Параметр `readonly => true` запрещает изменение настроек во время выполнения скрипта.

Секция `exception_handling` управляет реакцией приложения на ошибки и исключения. Она задает правила вывода на экран, логирования и определения критичных ошибок.

`debug` определяет, показывать ли ошибки в браузере. `true` — только для разработки: на боевых серверах это может привести к раскрытию стека вызовов, путей файлов и других конфиденциальных данных. `false` обязательно для боевого сервера, но тогда для анализа ошибок нужно настроить секцию `log`.

`handled_errors_types` — маска типов ошибок, которые система будет обрабатывать. `exception_errors_types` — маска типов, при которых система выбросит исключение. Маски используют битовые операции: например, `E_ALL & ~E_NOTICE` означает все типы ошибок, кроме уведомлений.

`ignore_silence` отменяет действие оператора подавления ошибок `@`. `assertion_throws_exception` преобразует неудачные `assert()` в исключения, `assertion_error_type` задает тип ошибки.

`log` задает настройки логирования: `settings.file` — путь к файлу относительно корня сайта, `settings.log_size` — максимальный размер в байтах. Для своего класса укажите `class_name`, `required_file` и произвольные `settings`.

## Границы

- Покрывает: секции `connections` и `exception_handling` — `debug`, маски ошибок, `ignore_silence`, `assert`, `log`.
- Не покрывает: общую структуру файлов настроек и параметры соединения в коде.
- Смежное — `@docs/framework/settings/settings-file.md`; `@docs/database/configuration/connection-settings.md`.

## Как выбрать

- Разработка — `debug => true`; боевой сервер — `debug => false` с настроенным `log`.
- Нужно скрыть уведомления — исключить их маской вроде `E_ALL & ~E_NOTICE`; нужны все типы — `E_ALL`.

## Параметры

- `connections.value.default.className` — класс соединения, например `MysqliConnection`.
- `exception_handling.value.debug` — показывать ошибки в браузере.
- `handled_errors_types` / `exception_errors_types` — битовые маски.
- `ignore_silence` — отменить действие `@`.
- `log.settings.file` / `log_size` — файл лога и его размер.
- `log.class_name` / `required_file` — собственный класс логирования.

## Пример

```php
'exception_handling' => [
    'value' => [
        'debug' => true,
        'handled_errors_types' => E_ALL & ~E_NOTICE & ~E_STRICT & ~E_USER_NOTICE,
        'exception_errors_types' => E_ALL & ~E_NOTICE & ~E_WARNING & ~E_STRICT & ~E_USER_WARNING & ~E_USER_NOTICE & ~E_COMPILE_WARNING & ~E_DEPRECATED,
        'ignore_silence' => false,
        'assertion_throws_exception' => true,
        'assertion_error_type' => 256,
        'log' => [
            'settings' => [
                'file' => 'bitrix/modules/error.log',
                'log_size' => 1000000,
            ],
        ],
    ],
    'readonly' => false,
],
```

## Антипаттерны

### ❌ `debug => true` на боевом сервере
**Почему плохо:** посетители видят стек вызовов, пути файлов и параметры запросов, что помогает атакующему.
**Как надо:** выключать `debug` в production и анализировать ошибки по логу.

### ❌ Отключенное логирование при `debug => false`
**Почему плохо:** ошибки нигде не фиксируются, и причины сбоев невозможно найти.
**Как надо:** настраивать секцию `log` с файлом вне публичной части.

## Чек-лист

- [ ] На боевом сервере `debug` выключен?
- [ ] При `debug => false` настроена секция `log` с файлом вне публичной части?
- [ ] Секция `connections` помечена `readonly => true`?
- [ ] Маски `handled_errors_types` и `exception_errors_types` заданы битовыми операциями?
- [ ] `log.settings.file` указывает путь вне публичной части?

## Связанные разделы

- @docs/framework/settings/settings-file.md — структура файлов настроек.
- @docs/database/configuration/connection-settings.md — параметры подключения.
- @docs/framework/controllers/errors.md — вывод ошибок в контроллере.
