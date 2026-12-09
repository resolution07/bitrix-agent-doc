---
title: "Подключение Redis"
description: "Параметры соединения Redis в Bitrix: host, port, password, persistent, timeout, readTimeout, serializer, compression и failover, кластер через servers."
ai_summary: "Redis подключают классом RedisConnection в секции connections. Параметры: host, port, password, persistent, timeout, readTimeout, serializer, compression, compression_level и failover. Кластер задают массивом servers; политику сбоев — failover. Для сессий используется секция session, таймаут чтения в обеих секциях называется readTimeout."
tags: [bitrix, d7, database, redis, key-value, cluster]
---

# Подключение Redis

## Описание

Redis в Bitrix Framework используется для кеширования, управления сессиями и
обработки очередей задач. Именованное соединение задают в секции `connections`
файла `/bitrix/.settings.php`; класс подключения —
`\Bitrix\Main\Data\RedisConnection`.

Для хранения сессий используйте секцию `session`. В текущем ядре обе секции
используют параметр `readTimeout` для таймаута чтения. Обработчик сессий не
использует ключ `read_timeout`.

## Границы

- Покрывает: `RedisConnection`, параметры `host`, `port`, `password`, `persistent`, `timeout`, `readTimeout`, `serializer`, `compression` и `failover`.
- Не покрывает: хранение сессий и использование Redis как хранилища.
- Смежное — `@docs/database/nosql/redis.md`, `@docs/framework/sessions/session-basics.md`.

## Как выбрать

- Один сервер — `host` и `port`.
- Кластер — массив `servers` и политика `failover`.
- Нужны сессии — секция `session`, а не `connections`.

## Параметры

- `host` — хост сервера, по умолчанию `localhost`.
- `port` — порт, по умолчанию `6379`.
- `password` — пароль для аутентификации (с main 25.800.0).
- `persistent` — постоянное соединение `pconnect` для одиночного сервера или
  `persistent` в кластере.
- `timeout` — таймаут подключения в секундах.
- `readTimeout` — таймаут чтения в секундах.
- `serializer` — сериализатор `Redis::OPT_SERIALIZER`, по умолчанию
  `SERIALIZER_PHP` или `SERIALIZER_IGBINARY`, если доступен.
- `compression` — тип компрессии `Redis::OPT_COMPRESSION`, например
  `COMPRESSION_LZ4`, `COMPRESSION_ZSTD`.
- `compression_level` — уровень компрессии `Redis::OPT_COMPRESSION_LEVEL`.
- `failover` — политика failover кластера `RedisCluster::OPT_SLAVE_FAILOVER`.
- `servers` — массив серверов с `host` и `port` вместо `host` и `port`.

## Пример

```php
'redis' => [
    'className' => \Bitrix\Main\Data\RedisConnection::class,
    'host' => '127.0.0.1',
    'port' => 6379,
    'password' => 'secret',
    'persistent' => true,
    'timeout' => 1.5,
    'readTimeout' => 1.0,
    'serializer' => \Redis::SERIALIZER_IGBINARY,
    'compression' => \Redis::COMPRESSION_LZ4,
    'compression_level' => \Redis::COMPRESSION_ZSTD_MAX,
],
```

```php
'redis.cluster' => [
    'className' => \Bitrix\Main\Data\RedisConnection::class,
    'servers' => [
        ['host' => '10.0.0.30', 'port' => 6379],
        ['host' => '10.0.0.31', 'port' => 6379],
        ['host' => '10.0.0.32', 'port' => 6379],
    ],
    'failover' => \RedisCluster::FAILOVER_DISTRIBUTE,
    'persistent' => true,
    'timeout' => 1.5,
    'readTimeout' => 1.0,
],
```

## Антипаттерны

### ❌ Ключ `read_timeout` для обработчика сессий

**Почему плохо:** обработчик сессий не использует `read_timeout`; параметр
игнорируется, и таймаут чтения остается значением по умолчанию.
**Как надо:** задавать `readTimeout` в секции `session`.


### ❌ Кластер Redis без `failover`

**Почему плохо:** при сбое узла поведение клиента не определено, запросы могут
завершаться ошибками вместо переключения на доступную реплику.
**Как надо:** задавать политику `failover` при нескольких серверах.

## Чек-лист

- [ ] Для сессий задан `readTimeout`, а не `read_timeout`?
- [ ] Для кластера задана политика `failover`?
- [ ] `serializer` и `compression` соответствуют возможностям расширения?
- [ ] Пароль передан через `password`, а не в строке хоста?
- [ ] Таймауты `timeout` и `readTimeout` заданы в секундах?

## Связанные разделы

- @docs/database/nosql/redis.md — настройка и использование Redis.
- @docs/framework/sessions/session-basics.md — хранение сессий.
- @docs/database/configuration/extra-connections.md — именованные соединения.
