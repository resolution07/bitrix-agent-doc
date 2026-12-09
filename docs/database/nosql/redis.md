---
title: "Redis как NoSQL-хранилище"
description: "Настройка Redis в Bitrix: именованные соединения, режимы кластера Multi-Master и Master-Slave, хранение сессий и два способа работы с соединением."
ai_summary: "Redis используют для кеширования, сессий и очередей. Соединения задают в секции connections, сессии — в секции session. Кластер бывает Multi-Master (равноправные мастера) и Master-Slave (запись в один мастер). Соединение получают через Application::getConnection(), нативные методы — через getResource()."
tags: [bitrix, d7, database, nosql, redis, cluster, session]
---

# Redis как NoSQL-хранилище

## Описание

В рамках NoSQL-подхода Bitrix Framework поддерживает работу с key-value
хранилищами: Redis — для кеширования, управления сессиями и обработки очередей
задач, Memcached — только для кеширования данных.

Разные подключения Redis можно использовать для разных целей или распределения
нагрузки.

## Границы

- Покрывает: Redis для кеша, сессий и очередей, именованные соединения, режимы Multi-Master и Master-Slave, `getResource()`.
- Не покрывает: параметры соединения Redis и выбор хранилища Memcached.
- Смежное — `@docs/database/configuration/redis-connections.md`, `@docs/framework/sessions/session-basics.md`.

## Как выбрать

- Все узлы равноправны — кластер Multi-Master со списком `servers`.
- Запись идет в один мастер — Master-Slave с одним сервером.
- Нужно хранение сессий — обработчик в секции `session`.

## Параметры

- `connections['value']['custom.redis']` — именованное соединение для
  `Application::getConnection()`.
- `session['value']['handlers']['general']` — обработчик хранения сессий.
- `servers` — массив узлов кластера с `host` и `port`.
- `serializer`, `persistent`, `failover`, `timeout`, `readTimeout` — общие
  параметры кластера.

## Пример

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class,
            // настройки существующего подключения в БД
        ],
        'custom.redis' => [
            'className' => \Bitrix\Main\Data\RedisConnection::class,
            'port' => 6379,
            'host' => '127.0.0.1',
            'serializer' => \Redis::SERIALIZER_IGBINARY,
        ],
        'custom2.redis' => [
            'className' => \Bitrix\Main\Data\RedisConnection::class,
            'port' => 6379,
            'host' => '127.0.0.4',
            'serializer' => \Redis::SERIALIZER_IGBINARY,
        ],
    ],
    'readonly' => true,
]
```

Кластер Multi-Master — все мастер-узлы перечислены в `servers`:

```php
// bitrix/.settings.php
return [
    // ...
    'session' => [
        'value' => [
            'mode' => 'default',
            'handlers' => [
                'general' => [
                    'type' => 'redis',
                    'servers' => [
                        ['port' => 6379, 'host' => '127.0.0.1'],
                        ['port' => 6379, 'host' => '127.0.0.2'],
                        ['port' => 6379, 'host' => '127.0.0.3'],
                    ],
                    'serializer' => \Redis::SERIALIZER_IGBINARY,
                    'persistent' => false,
                    'failover' => \RedisCluster::FAILOVER_DISTRIBUTE,
                    'timeout' => null,
                    'readTimeout' => null,
                ],
            ],
        ]
    ]
];
```

Кластер Master-Slave — указывают основной сервер, слейвы Redis обнаружит сам:

```php
return [
    'session' => [
        'value' => [
            'mode' => 'default',
            'handlers' => [
                'general' => [
                    'type' => 'redis',
                    'servers' => [
                        ['port' => 30015, 'host' => '127.0.0.1'],
                    ],
                ],
            ],
        ],
    ],
];
```

Работа с соединением:

```php
/**
 * @var \Bitrix\Main\Data\RedisConnection $connection
 */
$connection = \Bitrix\Main\Application::getConnection('custom.redis');
$connection->set('foo', 'bar');
$connection->get('foo');

/**
 * Можно получить объект подключения напрямую
 *
 * @var \Redis
 */
$resource = $connection->getResource();
$resource->setnx('foo', 'bar');
```

## Антипаттерны

### ❌ Обращение к нативному Redis для обычных операций

**Почему плохо:** прямой доступ через `getResource()` обходит интеграцию с
фреймворком и усложняет замену хранилища.
**Как надо:** использовать `RedisConnection`; `getResource()` — только для
специфичных операций, недоступных через стандартный API.

### ❌ Смешивание секций `session` и `connections`

**Почему плохо:** `session` задает обработчик хранения сессий, а `connections` —
именованные соединения; настройка только одной секции не покрывает вторую задачу.
**Как надо:** задавать обработчик в `session`, а соединения для кода — в
`connections`.

## Чек-лист

- [ ] Обработчик сессий задан в `session`, а соединения — в `connections`?
- [ ] Для Multi-Master перечислены все мастер-узлы в `servers`?
- [ ] Для Master-Slave указан только основной сервер?
- [ ] Обычные операции идут через `RedisConnection`, а не `getResource()`?
- [ ] Ключ соединения совпадает с именем в `getConnection()`?

## Связанные разделы

- @docs/database/configuration/redis-connections.md — параметры соединения Redis.
- @docs/database/nosql/memcached.md — Memcached как key-value хранилище.
- @docs/framework/sessions/session-basics.md — выбор обработчика сессий.
