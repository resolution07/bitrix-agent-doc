---
title: "Конфигурация подключения к базе данных"
description: "Секция connections в /bitrix/.settings.php: драйверы MySQL, PostgreSQL, MSSQL и Oracle, режимы persistent и deferred, флаг readonly и совместимость с dbconn.php."
ai_summary: "Параметры подключения к БД хранятся в /bitrix/.settings.php в секции connections. className задает драйвер (MysqliConnection, PgsqlConnection и др.), options — режим соединения (1 — PERSISTENT, 2 — DEFERRED). Секцию помечают readonly => true. Файл dbconn.php относится к классическому ядру и не заменяет connections."
tags: [bitrix, d7, database, configuration, connection, settings]
---

# Конфигурация подключения к базе данных

## Описание

Конфигурация подключения к базе данных в Bitrix Framework хранится в файле
`/bitrix/.settings.php` в секции `connections`.

Файл `/bitrix/php_interface/dbconn.php` относится к классическому ядру. Ядро
продолжает подключать его при загрузке для совместимости, например для констант
и параметров отладки `$DBDebug` и `$DBDebugToFile`. Параметры подключения для
`Application::getConnection()` и ORM задавайте в секции `connections`.

Настройки подключения в `dbconn.php` не заменяют секцию `connections`. При
загрузке ядро сбрасывает переменные `$DBHost`, `$DBName`, `$DBLogin` и
`$DBPassword` из `dbconn.php`. Сохраняйте сам файл для совместимости.

## Границы

- Покрывает: секцию `connections` в `/bitrix/.settings.php`, драйверы `MysqliConnection`, `PgsqlConnection`, `MssqlConnection`, `OracleConnection`, режимы `options` и `readonly`.
- Не покрывает: дополнительные именованные соединения и подключение Redis.
- Смежное — `@docs/database/configuration/extra-connections.md`, `@docs/database/configuration/redis-connections.md`.

## Как выбрать

- Нужно постоянное соединение — `options => 1` (`Connection::PERSISTENT`).
- Нужно отложенное соединение — `options => 2` (`Connection::DEFERRED`).
- Нужно обычное соединение — `options => 0`.

## Параметры

- `className` — класс драйвера: `\Bitrix\Main\DB\MysqliConnection` (MySQL),
  `\Bitrix\Main\DB\PgsqlConnection` (PostgreSQL),
  `\Bitrix\Main\DB\MssqlConnection` (MS SQL),
  `\Bitrix\Main\DB\OracleConnection` (Oracle).
- `host`, `database`, `login`, `password` — параметры соединения.
- `options` — режим подключения: `1` (`Connection::PERSISTENT`) — постоянное
  соединение, `2` (`Connection::DEFERRED`) — отложенное, `3` — оба флага,
  `0` — обычное соединение.
- `readonly` — запрещает изменение настроек во время выполнения скрипта.

## Пример

```php
'connections' => [
    'value' => [
        // Основное соединение с базой данных
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class, // Используем драйвер MySQLi для соединения
            'host' => 'localhost', // Хост базы данных
            'database' => 'bx', // Имя базы данных
            'login' => 'db_user', // Имя пользователя БД
            'password' => '***', // Пароль пользователя
            'options' => 2, // Дополнительные опции соединения (2 — отложенное соединение)
        ],
    ],
    'readonly' => true, // Запрещает изменение настроек во время выполнения скрипта
],
```

## Антипаттерны

### ❌ Настройка подключения только в `dbconn.php`

**Почему плохо:** ядро сбрасывает `$DBHost`, `$DBName`, `$DBLogin` и
`$DBPassword` из `dbconn.php`, а `Application::getConnection()` и ORM читают
секцию `connections`. Настройки в старом файле не применятся.
**Как надо:** задавать параметры в `connections` файла `.settings.php`, а
`dbconn.php` оставлять только для совместимости.

### ❌ `readonly => false` для секции `connections`

**Почему плохо:** настройки подключения можно изменить во время работы скрипта,
что приводит к непредсказуемому поведению и ошибкам.
**Как надо:** устанавливать `readonly => true`.

## Исключения и legacy

- `/bitrix/php_interface/dbconn.php` относится к классическому ядру: файл оставляют только для совместимости, параметры задают в `connections`.

## Чек-лист

- [ ] Параметры подключения заданы в секции `connections`, а не в `dbconn.php`?
- [ ] `className` соответствует используемой СУБД?
- [ ] У секции `connections` стоит `readonly => true`?
- [ ] Режим `options` выбран осознанно?
- [ ] `dbconn.php` сохранен для совместимости, но не используется как источник параметров?

## Связанные разделы

- @docs/framework/settings/settings-file.md — конфигурация ядра и размещение в `/local/`.
- @docs/database/configuration/extra-connections.md — дополнительные соединения и ORM.
- @docs/database/configuration/redis-connections.md — параметры подключения Redis.
