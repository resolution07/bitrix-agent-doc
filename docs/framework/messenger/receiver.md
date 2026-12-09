---
title: "Обработчик сообщений очереди"
description: "Класс-обработчик на базе AbstractReceiver: метод process, типы исключений для повторов и отбраковки сообщений, логирование результата."
ai_summary: "Обработчик наследует AbstractReceiver и реализует process(MessageInterface): void. UnprocessableMessageException означает неподходящее сообщение, UnrecoverableMessageException — повтор не нужен, RecoverableMessageException — временная ошибка. Другие исключения обрабатываются по retry_strategy."
tags: [bitrix, messenger, receiver, exceptions, retry]
---

# Обработчик сообщений очереди

## Описание

Каждая очередь использует свой обработчик. Он должен обработать сообщение и выбросить исключение при ошибке.

Чтобы создать обработчик, наследуйтесь от класса `AbstractReceiver` и реализуйте метод `process`. Метод возвращает `void`, когда сообщение успешно обработано, или бросает исключение.

Используйте разные исключения для разных сценариев:

- `UnprocessableMessageException` — сообщение не подходит для этого обработчика. Пример: в очередь для обработки задач пришло сообщение о пользователе.
- `UnrecoverableMessageException` — сообщение устарело и повторная обработка не нужна. Пример: сообщение содержит `ID` удаленного объекта.
- `RecoverableMessageException` — временная ошибка, стоит повторить попытку. Можно указать задержку в секундах через метод `getRetryDelay()`. Если возвращает `null`, используются настройки повтора из конфигурации очереди.
- Другие исключения — критические ошибки обработки. Система применит к ним настройки `retry_strategy` из конфигурации очереди.

Обработчик регистрируется в параметре `handler` конфигурации очереди. Классы можно создать командой `make:messagehandler`; генератор размещает обработчик в пространстве имен `...\Internals\Integration\...\MessageHandler`, полное имя нужно указать в конфигурации.

Если обработчик пишет в лог, задайте непустую константу `LOG_FILENAME` в `/local/php_interface/init.php`. Без нее `createDefault()` возвращает `NullLogger`, который не сохраняет сообщения.

## Границы

- Покрывает: `AbstractReceiver`, метод `process()`, исключения `Unprocessable`, `Unrecoverable` и `Recoverable`, `getRetryDelay()`, `LOG_FILENAME`.
- Не покрывает: конфигурацию `retry_strategy` и регистрацию очереди.
- Смежное — `@docs/framework/messenger/retry-and-limits.md`, `@docs/framework/messenger/queue-configuration.md`.

## Как выбрать

- Сообщение не для этого обработчика — `UnprocessableMessageException`.
- Объект из сообщения удален — `UnrecoverableMessageException`.
- Сервис временно недоступен — `RecoverableMessageException`, при необходимости с `getRetryDelay()`.
- Ошибка непредвиденная — другое исключение и `retry_strategy` очереди.

## Параметры

- `process(MessageInterface $message): void` — обработка сообщения.
- `UnprocessableMessageException` — сообщение не для этого обработчика.
- `UnrecoverableMessageException` — повтор не требуется.
- `RecoverableMessageException` — временная ошибка, возможно с `getRetryDelay()`.
- `LOG_FILENAME` — путь к файлу лога вне публичной папки.

## Пример

```php
class MyReceiver extends AbstractReceiver
{
    protected function process(MessageInterface $message): void
    {
        if (!($message instanceof MyMessage))
        {
            throw new UnprocessableMessageException($message);
        }

        $logger = (new LoggerFactory())->createDefault();
        $logger->info(
            'Queue message: item {itemId}, text {text}',
            [
                'itemId' => $message->itemId,
                'text' => $message->text,
            ]
        );
    }
}
```

## Антипаттерны

### ❌ Возврат `false` вместо исключения при ошибке
**Почему плохо:** контракт метода — `void`, поэтому ошибка не будет замечена и сообщение считается обработанным.
**Как надо:** бросать подходящее исключение: `RecoverableMessageException` для временной ошибки, `UnrecoverableMessageException` для окончательной.

### ❌ `UnprocessableMessageException` для временной ошибки
**Почему плохо:** сообщение будет отбраковано без повторов, хотя проблема была в недоступности сервиса.
**Как надо:** использовать `RecoverableMessageException`, чтобы система повторила попытку.

## Чек-лист

- [ ] Класс наследует `AbstractReceiver` и реализует `process()`?
- [ ] При ошибке бросается исключение, а не возвращается `false`?
- [ ] Для временной ошибки используется `RecoverableMessageException`?
- [ ] `UnprocessableMessageException` не применяется к временным сбоям?
- [ ] `LOG_FILENAME` задан, если обработчик пишет в лог?

## Связанные разделы

- @docs/framework/messenger/retry-and-limits.md — стратегия повторов.
- @docs/framework/messenger/queue-configuration.md — регистрация обработчика.
- @docs/advanced/logger/overview-and-loggers.md — настройка логирования.
