---
title: "Memcached как NoSQL-хранилище"
description: "Настройка Memcached в Bitrix: именованные соединения, распределение нагрузки через servers и weight, получение соединения и нативные операции."
ai_summary: "Memcached в Bitrix используют только для кеширования. Соединение задают в секции connections классом MemcachedConnection. Несколько серверов перечисляют в servers с weight. Соединение получают через Application::getConnection(), нативные методы — через getResource()."
tags: [bitrix, d7, database, nosql, memcached, key-value]
---

# Memcached как NoSQL-хранилище

## Описание

Memcached в Bitrix Framework применяется только для кеширования данных.
Подключение задают в секции `connections` файла `/bitrix/.settings.php`,
класс — `\Bitrix\Main\Data\MemcachedConnection`.

Распределение нагрузки между серверами настраивают параметром `servers`: чем
больше `weight` сервера, тем больше запросов он получает.

## Границы

- Покрывает: Memcached только для кеширования, соединение `MemcachedConnection`, `servers`, `weight` и `getResource()`.
- Не покрывает: параметры классов Memcache и Memcached и хранение сессий.
- Смежное — `@docs/database/configuration/memcached-connections.md`, `@docs/database/nosql/redis.md`.

## Как выбрать

- Нужно кеширование данных — Memcached.
- Нужны сессии или очереди — Redis.

## Параметры

- `host`, `port` — адрес одиночного сервера.
- `servers` — массив серверов; каждый элемент содержит `host`, `port` и
  `weight` (по умолчанию `1`).
- `className` — `\Bitrix\Main\Data\MemcachedConnection`.
- `getResource()` — возвращает объект `\Memcached` для нативных операций.

## Пример

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class,
            // ... настройки существующего подключения в БД
        ],
        'custom.memcached' => [
            'className' => \Bitrix\Main\Data\MemcachedConnection::class,
            'port' => 11211,
            'host' => '127.0.0.1',
        ],
        'custom2.memcached' => [
            'className' => \Bitrix\Main\Data\MemcachedConnection::class,
            'port' => 11211,
            'host' => '127.0.0.4',
        ],
    ],
    'readonly' => true,
]
```

Кластер с распределением нагрузки:

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class,
            // ... настройки существующего подключения в БД
        ],
        'custom.memcached' => [
            'className' => \Bitrix\Main\Data\MemcachedConnection::class,
            'servers' => [
                [
                    'port' => 11211,
                    'host' => '127.0.0.1',
                    'weight' => 1,
                ],
                [
                    'port' => 11211,
                    'host' => '127.0.0.2',
                    'weight' => 1,
                ],
            ],
        ],
    ],
    'readonly' => true,
]
```

Получение соединения:

```php
/**
 * @var \Bitrix\Main\Data\MemcachedConnection $connection
 */
$connection = \Bitrix\Main\Application::getConnection('custom.memcached');
$connection->set('foo', 'bar');
$connection->get('foo');

/**
 * Можно получить объект подключения напрямую
 *
 * @var \Memcached
 */
$resource = $connection->getResource();
$resource->flush();
```

## Антипаттерны

### ❌ Использование Memcached для сессий или очередей

**Почему плохо:** в Bitrix Framework Memcached предназначен только для
кеширования; для сессий и очередей используется Redis.
**Как надо:** выбирать Redis для сессий и очередей, Memcached — для кеша.

### ❌ Разные `weight` без необходимости

**Почему плохо:** при неравных весах нагрузка распределяется непропорционально,
и часть серверов простаивает.
**Как надо:** для равномерного распределения задавать одинаковые значения
`weight` всем серверам.

## Чек-лист

- [ ] Memcached используется только для кеша, а не для сессий?
- [ ] `weight` одинаков у серверов, если нагрузка должна делиться равномерно?
- [ ] Соединение получено через `Application::getConnection('имя')`?
- [ ] Нативные операции выполняются через `getResource()`?
- [ ] Кластер описан массивом `servers`?

## Связанные разделы

- @docs/database/configuration/memcached-connections.md — параметры соединений Memcache и Memcached.
- @docs/database/nosql/redis.md — Redis как key-value хранилище.
- @docs/performance/caching/overview.md — кеширование в Bitrix.
