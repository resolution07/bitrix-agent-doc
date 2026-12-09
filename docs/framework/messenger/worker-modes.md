---
title: "Запуск обработчика очередей"
description: "Режимы web и cli, команда messenger:consume с выбором очередей, --time-limit и --sleep, а также собственная реализация через ReceiverInterface."
ai_summary: "В режиме web воркер запускается фоновой задачей, в cli — командой messenger:consume в бесконечном цикле. Команда принимает имена очередей, -t/--time-limit и --sleep. Для особых сценариев реализуют ReceiverInterface с run, setLimit, setQueueId и setBroker."
tags: [bitrix, messenger, worker, cli, consume]
---

# Запуск обработчика очередей

## Описание

Система поддерживает два режима обработки. `web` — обработка через фоновые задачи, работает по умолчанию и без дополнительных настроек. `cli` — консольный режим, требует настройки и предоставляет больше возможностей для управления обработкой. Для производственной среды рекомендуется `cli`-режим с супервизором.

Чтобы использовать консольный режим, установите в конфигурации `'run_mode' => 'cli'`. Основная команда `php bitrix.php messenger:consume` запускает обработчики для всех очередей в бесконечном цикле.

Можно указать несколько очередей: `messenger:consume first_queue second_queue`. Дополнительные опции: `-t, --time-limit` — ограничить время работы в секундах, `--sleep` — пауза между итерациями (по умолчанию 1 секунда).

Метод `Worker::process()` выполняет один проход по настроенным очередям. Цикл повторных проходов и паузы между ними организует команда `messenger:consume`.

Для особых сценариев можно реализовать собственный обработчик через интерфейс `ReceiverInterface`. При этом необходимо самостоятельно управлять получением сообщений из брокера, подтверждением успешной обработки `ack` и обработкой ошибок `reject`. Методы интерфейса: `run()` — обработка и `ReceiverException` при неудаче, `setLimit(int $limit)`, `setQueueId(string $queueId)`, `setBroker(BrokerInterface $broker)`.

## Границы

- Покрывает: режимы `web` и `cli`, команду `messenger:consume`, опции `-t/--time-limit` и `--sleep`, `Worker::process()`, `ReceiverInterface`.
- Не покрывает: параметры очередей и стратегию повторной обработки.
- Смежное — `@docs/framework/messenger/queue-configuration.md`, `@docs/framework/background-jobs/background-tasks.md`.

## Как выбрать

- Производственная среда — `run_mode = cli` с супервизором.
- Обработка без дополнительных настроек — `run_mode = web` с фоновыми задачами.
- Нужно обрабатывать только часть очередей — передайте их имена в `messenger:consume`.
- Нужен собственный цикл обработки — реализуйте `ReceiverInterface`.

## Параметры

- `run_mode = web` — воркер через фоновые задачи.
- `run_mode = cli` — воркер через консольную команду.
- `messenger:consume [очереди]` — выбор очередей.
- `-t, --time-limit` — ограничение времени работы.
- `--sleep` — пауза между итерациями, по умолчанию 1 секунда.
- `ReceiverInterface::run()` — собственная обработка.

## Пример

```bash prompt="$"
$ php bitrix.php messenger:consume
```

```bash prompt="$"
# Обрабатывает очередь second_queue 60 секунд с паузой 2 секунды между проверками
$ php bitrix.php messenger:consume second_queue -t 60 --sleep 2
```

```php
interface ReceiverInterface
{
    /**
     * Основной метод обработки
     * @throws ReceiverException
     */
    public function run(): void;

    // Установка лимита сообщений за одну итерацию
    public function setLimit(int $limit): self;

    // Назначение очереди
    public function setQueueId(string $queueId): self;

    // Выбор брокера
    public function setBroker(BrokerInterface $broker): self;
}
```

## Антипаттерны

### ❌ Запуск `messenger:consume` без супервизора в production
**Почему плохо:** процесс завершится при ошибке или перезагрузке сервера, и очередь перестанет обрабатываться без уведомления.
**Как надо:** запускать команду под супервизором, который перезапускает процесс.

### ❌ Собственный `ReceiverInterface` без `ack` и `reject`
**Почему плохо:** сообщения либо теряются, либо остаются в очереди и обрабатываются повторно бесконечно.
**Как надо:** подтверждать успешную обработку и явно обрабатывать ошибки через `reject`.

## Чек-лист

- [ ] `messenger:consume` запущен под супервизором в production?
- [ ] `run_mode` в конфигурации совпадает со способом запуска?
- [ ] Для ограниченной обработки заданы `--time-limit` и `--sleep`?
- [ ] Собственный `ReceiverInterface` подтверждает `ack` и обрабатывает `reject`?
- [ ] Имена очередей в команде совпадают с ключами `queues`?

## Связанные разделы

- @docs/framework/console-commands/system-commands.md — команда `messenger:consume`.
- @docs/framework/messenger/queue-configuration.md — `run_mode` и очереди.
- @docs/framework/background-jobs/background-tasks.md — фоновые задачи в режиме `web`.
