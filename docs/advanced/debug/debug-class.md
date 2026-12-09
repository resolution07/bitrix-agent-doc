---
title: "Класс Debug: логирование и замеры времени"
description: "Bitrix\\Main\\Diag\\Debug: writeToFile, dump, dumpToFile для вывода данных и startTimeLabel/endTimeLabel для замера времени выполнения."
ai_summary: "Debug записывает переменные в файл и замеряет время участков кода. writeToFile() и dumpToFile() пишут в __bx_log.log или указанный путь, dump() выводит на экран. Замеры выполняются парой startTimeLabel()/endTimeLabel(), результаты — getTimeLabels()."
tags: [bitrix, debug, logging, d7, profiling]
---

# Класс Debug: логирование и замеры времени

## Описание

Класс `Debug` помогает записывать данные в файл и замерять время выполнения кода. Он может использоваться для отладки AJAX-запросов и CRON-задач.

Методы:

- `writeToFile($var, $varName = "", $fileName = "")` — записывает значение переменной в файл. Для массивов используется `print_r()`, остальные типы преобразуются в строку.
- `dump($var, $varName = "", $return = false)` — выводит структурированное представление переменной на экран или возвращает строкой.
- `dumpToFile($var, $varName = "", $fileName = "")` — пишет в файл детальное представление в формате `var_dump()`.

## Границы

- Покрывает: `Bitrix\Main\Diag\Debug` — `writeToFile()`, `dump()`, `dumpToFile()`, `startTimeLabel()`, `endTimeLabel()`, `getTimeLabels()`, путь `__bx_log.log`.
- Не покрывает: штатное логирование через `Logger` и форматтеры, визуальную панель отладки.
- Смежное — `@docs/advanced/debug/sql-tracker.md`, `@docs/advanced/logger/overview-and-loggers.md`.

## Параметры

- `$var` — переменная для вывода или записи (обязательный).
- `$varName` — заголовок перед содержимым для идентификации записи.
- `$fileName` — путь к файлу относительно корня сайта. Если не задан, используется `__bx_log.log` в корне сайта.
- `$return` — если `true`, `dump()` возвращает строку вместо вывода.

## Пример

Запись в файл:

```php
use Bitrix\Main\Diag\Debug;

// Запись в файл по умолчанию
Debug::writeToFile($_SERVER, 'Данные сервера');

// Запись в указанный файл
Debug::writeToFile($myArray, 'Мой массив', 'local/test_log.txt');
```

Вывод на экран и получение строки:

```php
use Bitrix\Main\Diag\Debug;

// Вывод на экран
Debug::dump($_SERVER, 'Данные сервера');

// Получение результата в виде строки
$debugInfo = Debug::dump($myObject, 'Объект', true);
echo $debugInfo;
```

Структурированная запись в файл:

```php
use Bitrix\Main\Diag\Debug;

// Запись структурированных данных в файл
Debug::dumpToFile($_SESSION, 'Текущая сессия', 'local/logs/session_dump.log');
```

Замер времени:

```php
use Bitrix\Main\Diag\Debug;

// Начинаем замер времени для участка кода с меткой "foo"
Debug::startTimeLabel("foo");
someSlowFunction();
// Завершаем замер для "foo"
Debug::endTimeLabel("foo");

// Начинаем замер времени для следующего участка кода с меткой "bar"
Debug::startTimeLabel("bar");
someOtherFunction();
// Завершаем замер для "bar"
Debug::endTimeLabel("bar");

// Выводим все результаты замеров времени
print_r(Debug::getTimeLabels());
```

## Антипаттерны

### ❌ Лог внутри корня сайта
```php
// ПЛОХО
Debug::writeToFile($_SERVER, 'server', '__bx_log.log');
```
**Почему плохо:** файл `__bx_log.log` и другие файлы внутри корня сайта можно открыть по URL, например `https://example.com/__bx_log.log`, если веб-сервер не запрещает доступ. В лог попадают данные сервера, сессии и запросов.
**Как надо:** на рабочем сайте писать лог в папку вне корня сайта — путь начинается с `../`, например `../logs/debug.log`.

### ❌ Запись в несуществующую папку
```php
// ПЛОХО
Debug::writeToFile($data, 'debug', 'local/logs/debug.log');
```
**Почему плохо:** метод добавляет путь к `$_SERVER['DOCUMENT_ROOT']`, но не создает папки. Если папки нет, лог не запишется.
**Как надо:** заранее создать папку и выдать PHP права на запись в нее.

## Чек-лист

- [ ] Лог пишется вне корня сайта путем с `../`, а не в `__bx_log.log`?
- [ ] Папка для лога создана заранее и доступна PHP на запись?
- [ ] `dump()` не остается в коде, который отдает ответ пользователю?
- [ ] Замеры закрыты парой `startTimeLabel()`/`endTimeLabel()` с одинаковой меткой?

## Связанные разделы

- @docs/advanced/debug/sql-tracker.md — отслеживание SQL-запросов.
- @docs/advanced/logger/overview-and-loggers.md — штатное логирование через `Logger`.
