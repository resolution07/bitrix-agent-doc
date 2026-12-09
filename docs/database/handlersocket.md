---
title: "HandlerSocket"
description: "HandlerSocket для MySQL в Bitrix: ускорение SELECT-запросов, установка плагина, параметры handlersocket_threads и настройка подключения в .settings.php."
ai_summary: "HandlerSocket — протокол доступа к данным MySQL без обработки SQL, ускоряет только SELECT. Плагин собирают из исходников MySQL или используют MariaDB. В .settings.php указывают handlersocket.read в default и отдельное соединение HsphpReadConnection с host и port. Число потоков задают handlersocket_threads от 8 до 32."
tags: [bitrix, d7, database, handlersocket, mysql, performance]
---

# HandlerSocket

## Описание

HandlerSocket — это протокол доступа к данным MySQL. Он позволяет пропускать
стандартные этапы обработки SQL-запросов, чтобы быстрее получать данные.

HandlerSocket напрямую обращается к данным, не требуя парсинга, открытия таблиц
и оптимизации запросов, и поддерживает асинхронную обработку: несколько потоков
могут обрабатывать сотни тысяч запросов одновременно.

HandlerSocket ускоряет только SELECT-запросы. Для записи данных используйте
обычное SQL-подключение.

## Границы

- Покрывает: HandlerSocket, соединение `HsphpReadConnection`, ключ `handlersocket.read` и `handlersocket_threads`.
- Не покрывает: базовую конфигурацию соединений и оптимизацию запросов.
- Смежное — `@docs/database/configuration/connection-settings.md`, `@docs/performance/query-optimization/reduce-queries.md`.

## Как выбрать

- Преобладают SELECT-запросы — подключить HandlerSocket для чтения.
- Нужны INSERT, UPDATE или DELETE — обычное SQL-подключение.

## Параметры

- `handlersocket.read` — имя соединения, используемого для чтения.
- `className` — `\Bitrix\Main\Data\HsphpReadConnection` для соединения
  HandlerSocket.
- `host`, `port` — адрес сервера HandlerSocket; порт чтения обычно `9998`.
- `handlersocket_threads` — размер пула потоков в `my.cnf`, рекомендуется от
  `8` до `32`.

## Пример

Установка: соберите плагин из исходников MySQL либо используйте MariaDB, где
HandlerSocket включен по умолчанию. После установки добавьте параметры
HandlerSocket в конфигурационный файл MySQL.

Подключение в `/bitrix/.settings.php`:

```php
'default' => [
    'className' => \Bitrix\Main\DB\MysqliConnection::class,
    'handlersocket' => [
        'read' => 'handlersocket', // Использовать HandlerSocket для чтения
    ],
],
```

```php
'handlersocket' => [
    'className' => \Bitrix\Main\Data\HsphpReadConnection::class,
    'host' => 'localhost',  // Хост сервера HandlerSocket
    'port' => 9998,        // Порт для чтения (обычно 9998)
],
```

Полная конфигурация с двумя типами подключений:

```php
'connections' => [
    'value' => [
        // Основное соединение с MySQL базой данных через MySQLi
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class, // Используем драйвер MySQLi для соединения
            'host' => 'localhost:31006',     // Хост базы данных с указанием порта (нестандартный порт 31006)
            'database' => 'admin_bus',       // Имя базы данных
            'login' => 'admin_bus',          // Имя пользователя для доступа к БД
            'password' => 'admin_bus',       // Пароль пользователя
            'options' => 2,                  // Дополнительные опции соединения (2 - отложенное соединение)
            'handlersocket' => [             // Настройки HandlerSocket (альтернативный метод доступа к MySQL)
                'read' => 'handlersocket',  // Использование HandlerSocket для операций чтения
            ],
        ],
        // Настройки соединения HandlerSocket для чтения данных
        'handlersocket' => [
            'className' => \Bitrix\Main\Data\HsphpReadConnection::class, // Специальный класс для работы с HandlerSocket
            'host' => 'localhost',    // Хост HandlerSocket
            'port' => '9998',         // Порт HandlerSocket
        ],
    ],
    'readonly' => true, // Запрещает изменение настроек во время выполнения скрипта
],
```

## Антипаттерны

### ❌ Использование HandlerSocket для записи

**Почему плохо:** HandlerSocket ускоряет только SELECT-запросы; запись через
него невозможна.
**Как надо:** для INSERT, UPDATE и DELETE использовать обычное SQL-подключение.

### ❌ Пул потоков меньше 8

**Почему плохо:** слишком маленький `handlersocket_threads` не дает выигрыша в
производительности и создает очередь запросов.
**Как надо:** задавать `handlersocket_threads` в диапазоне от 8 до 32.

## Чек-лист

- [ ] HandlerSocket включен только для чтения, а запись идет через `MysqliConnection`?
- [ ] `host` и `port` указывают на запущенный сервер HandlerSocket?
- [ ] `handlersocket_threads` задан в диапазоне от 8 до 32?
- [ ] Плагин установлен или используется MariaDB?
- [ ] Соединение `handlersocket` описано в `connections`?

## Связанные разделы

- @docs/database/configuration/connection-settings.md — конфигурация соединений.
- @docs/performance/query-optimization/reduce-queries.md — оптимизация работы с базой данных.
- @docs/database/query-execution/select-queries.md — выполнение SELECT-запросов.
