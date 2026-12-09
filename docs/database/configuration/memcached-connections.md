---
title: "Подключение Memcache и Memcached"
description: "Параметры соединений Memcache и Memcached в Bitrix: host, port, persistent, connectionTimeout, serializer, кластер через servers и получение соединения."
ai_summary: "Memcache подключают классом MemcacheConnection, Memcached — MemcachedConnection. Одиночный сервер задают через host и port, кластер — массивом servers с weight. Сериализатор задается опцией serializer. Соединение получают через Application::getConnection('имя'), нативные методы доступны через getResource()."
tags: [bitrix, d7, database, memcache, memcached, key-value]
---

# Подключение Memcache и Memcached

## Описание

Memcache и Memcached — key-value хранилища, которые в Bitrix Framework
используются для кеширования данных. Подключение задается в секции
`connections` файла `/bitrix/.settings.php`.

Класс подключения Memcache — `\Bitrix\Main\Data\MemcacheConnection`, Memcached —
`\Bitrix\Main\Data\MemcachedConnection`.

## Границы

- Покрывает: `MemcacheConnection`, `MemcachedConnection`, параметры `host`, `port`, `persistent`, `connectionTimeout`, `serializer` и кластер `servers`.
- Не покрывает: использование Memcached как хранилища и выбор между Redis и Memcached.
- Смежное — `@docs/database/nosql/memcached.md`, `@docs/database/configuration/redis-connections.md`.

## Как выбрать

- Доступно расширение Memcache — `MemcacheConnection`.
- Доступно расширение Memcached — `MemcachedConnection`.
- Несколько серверов — массив `servers` с `weight` вместо `host` и `port`.

## Параметры

Memcache:

- `host` — хост сервера, по умолчанию `localhost`.
- `port` — порт сервера, по умолчанию `11211`.
- `connectionTimeout` — таймаут подключения в секундах.
- `persistent` — использовать постоянное соединение `pconnect`, по умолчанию `true`.

Memcached:

- `host`, `port` — адрес сервера.
- `persistent` — постоянный идентификатор `bx_cache`, по умолчанию `true`.
- `connectionTimeout` — таймаут подключения в миллисекундах, по умолчанию `1000`.
- `serializer` — сериализатор `Memcached::OPT_SERIALIZER`, например
  `\Memcached::SERIALIZER_PHP`.

Для кластера вместо `host` и `port` указывают `servers` — массив серверов с
параметрами `host`, `port` и `weight` (по умолчанию `1`).

## Пример

```php
'memcache' => [
    'className' => \Bitrix\Main\Data\MemcacheConnection::class,
    'host' => '127.0.0.1',
    'port' => 11211,
    'persistent' => true,
    'connectionTimeout' => 1,
],
```

```php
'memcache.cluster' => [
    'className' => \Bitrix\Main\Data\MemcacheConnection::class,
    'servers' => [
        ['host' => '10.0.0.10', 'port' => 11211, 'weight' => 2],
        ['host' => '10.0.0.11', 'port' => 11211, 'weight' => 1],
    ],
    'persistent' => true,
    'connectionTimeout' => 1,
],
```

```php
'memcached' => [
    'className' => \Bitrix\Main\Data\MemcachedConnection::class,
    'host' => '127.0.0.1',
    'port' => 11211,
    'persistent' => true,
    'connectionTimeout' => 1000,
    'serializer' => \Memcached::SERIALIZER_PHP,
],
```

```php
'memcached.cluster' => [
    'className' => \Bitrix\Main\Data\MemcachedConnection::class,
    'servers' => [
        ['host' => '10.0.0.20', 'port' => 11211, 'weight' => 1],
        ['host' => '10.0.0.21', 'port' => 11211, 'weight' => 1],
    ],
    'persistent' => true,
    'connectionTimeout' => 1000,
    'serializer' => \Memcached::SERIALIZER_PHP,
],
```

## Антипаттерны

### ❌ Работа с Memcached через `getResource()` без необходимости

**Почему плохо:** прямой доступ к нативным методам обходит интеграцию с
фреймворком и усложняет замену хранилища.
**Как надо:** использовать `MemcachedConnection`; `getResource()` — только для
специфичных операций вроде `flush()`.

### ❌ `connectionTimeout` в секундах для Memcached

**Почему плохо:** у `MemcachedConnection` таймаут задается в миллисекундах;
значение `1` фактически означает 1 мс и приводит к отказам подключения.
**Как надо:** указывать значение в миллисекундах, например `1000`.

## Чек-лист

- [ ] Класс соединения совпадает с установленным расширением PHP?
- [ ] `connectionTimeout` для `MemcachedConnection` задан в миллисекундах?
- [ ] Для кластера используется `servers`, а не `host` и `port`?
- [ ] `getResource()` применяется только для специфичных операций?
- [ ] `persistent` задан осознанно?

## Связанные разделы

- @docs/database/nosql/memcached.md — настройка и использование Memcached.
- @docs/database/configuration/redis-connections.md — параметры Redis.
- @docs/performance/caching/overview.md — кеширование в Bitrix.
