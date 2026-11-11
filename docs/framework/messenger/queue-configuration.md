---
title: "Конфигурация очередей сообщений"
description: "Глобальная и модульная конфигурация messenger: run_mode, brokers с параметрами table и module, queues с handler, broker, limit и total_processing_limit."
ai_summary: "Очереди настраивают в .settings.php: глобально для межмодульных очередей, модульно для очередей модуля. run_mode задает web или cli, brokers — хранилища, queues — обработчики. Брокер default обязателен в глобальной конфигурации."
tags: [bitrix, messenger, configuration, settings, brokers, queues]
---

# Конфигурация очередей сообщений

## Описание

Систему очередей нужно настроить в файле `.settings.php`. Конфигурация может быть глобальной — в файле `bitrix/.settings.php` для общих настроек и межмодульных очередей — и модульной, в файле `.settings.php` модуля, для очередей из этого модуля.

Конфигурацию очередей нужно указывать в файле `.settings.php` того модуля, к которому относятся очереди. В глобальном файле указываются только те очереди, которые одновременно используются в нескольких модулях.

Глобальную конфигурацию настраивают, когда очереди и брокер планируют использовать в разных модулях, например для интеграции между модулями. По умолчанию в `/bitrix/.settings.php` создается секция `messenger` с параметрами `run_mode` и `brokers`, где описан один брокер по умолчанию `default`. Брокер по умолчанию `default` должен всегда быть в глобальной конфигурации.

Режим `run_mode` определяет, как обрабатывать сообщения: `web` — в фоновых задачах, `cli` — в консольном скрипте. Брокеры `brokers` — доступные хранилища сообщений: `type` — тип брокера (сейчас поддерживается только `db`), `params` — параметры, включая `table` и `module`.

Очереди `queues` — список доступных очередей. Ключ — идентификатор очереди, значение — параметры: `handler` — класс-обработчик, `broker` — брокер очереди, `limit` — сообщений за раз, `total_processing_limit` — максимум одновременно обрабатываемых сообщений, `retry_strategy` — настройки повторов.

## Параметры

- `run_mode` — `web` или `cli`.
- `brokers.<name>.type` — тип брокера, `db`.
- `brokers.<name>.params.table` — таблица хранения сообщений.
- `brokers.<name>.params.module` — модуль таблицы, по умолчанию `main`.
- `queues.<name>.handler` — класс-обработчик.
- `queues.<name>.broker` — брокер очереди, по умолчанию `default`.
- `queues.<name>.limit` — по умолчанию 50.
- `queues.<name>.total_processing_limit` — по умолчанию 100.
- `queues.<name>.retry_strategy` — настройки повторной обработки.

## Пример

```php
return [
    'messenger' => [
        'value' => [
            'run_mode' => 'web', // web, cli
            'brokers' => [
                'default' => [
                    'type' => DbBroker::TYPE_CODE, // сейчас один тип — db
                    'params' => [
                        'table' => MessengerMessageTable::class,
                    ]
                ],
                'db_calendar' => [
                    'type' => 'db',
                    'params' => [
                        'table' => 'b_calendar_messages',
                        'module' => 'calendar',
                    ],
                ],
            ],
            'queues' => [
                'first_queue' => [
                    'handler' => MyReceiver::class,
                ],
                'google_section_sync' => [
                    'broker' => 'db_calendar',
                    'handler' => GoogleSectionReceiver::class,
                ],
            ],
        ],
        'readonly' => true,
    ],
];
```

## Антипаттерны

### ❌ Очереди нескольких модулей в глобальном файле
**Почему плохо:** конфигурация теряет владельца, при отключении модуля очередь остается и валится с ошибкой обработчика.
**Как надо:** описывать очередь в `.settings.php` ее модуля, а в глобальный файл выносить только межмодульные.

### ❌ Удаление брокера `default` из глобальной конфигурации
**Почему плохо:** очереди без явного `broker` используют `default`, и после удаления им негде хранить сообщения.
**Как надо:** всегда оставлять брокер `default` в глобальной секции `messenger`.

## Связанные разделы

- @docs/framework/messenger/messenger-overview.md — устройство очередей.
- @docs/framework/messenger/retry-and-limits.md — лимиты и повторы.
- @docs/framework/settings/smtp-and-messenger.md — секция `messenger` в настройках.
