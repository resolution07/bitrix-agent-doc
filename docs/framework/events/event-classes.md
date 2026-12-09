---
title: "Классы событий и обработчиков"
description: "Генерация события и обработчика командами make:event и make:eventhandler, типизированные свойства события и возврат EventResult из обработчика."
ai_summary: "make:event создает класс-наследник Event с readonly-свойствами и вызовом parent::__construct с модулем и именем события. make:eventhandler создает обработчик handle(), возвращающий EventResult. Данные передаются свойствами, а не массивом параметров."
tags: [bitrix, events, make-event, eventresult, console]
---

# Классы событий и обработчиков

## Описание

Bitrix Framework предоставляет CLI-команды для работы с событиями. Команда `make:event` создает событие, команда `make:eventhandler` — обработчик.

Команда `make:event` создаст файл `/local/modules/my.helpdesk/lib/Public/Event/TicketClosedEvent.php`. Класс наследует `Bitrix\Main\Event`, принимает данные в конструкторе как публичные readonly-свойства и вызывает `parent::__construct()` с идентификатором модуля и именем события. Теперь для отправки события можно использовать созданный класс, а не базовый.

Данные передаются как свойства события, а не через массив параметров. Это облегчает работу с данными: обработчик обращается к `$event->ticketId` и получает значение известного типа.

Команда `make:eventhandler` создает обработчик. В сгенерированном коде нет полного пути к классу события — укажите его в аргументах метода `handle()` или добавьте конструкцию `use`.

Обработчик может возвращать результат. Это необязательно: можно вернуть `null` или ничего для методов с типом `void`. Если обработчик должен повлиять на дальнейшую логику, например запретить операцию или передать дополнительные параметры, используйте `Bitrix\Main\EventResult` с типами `SUCCESS`, `ERROR` или `UNDEFINED`.

## Границы

- Покрывает: `make:event`, `make:eventhandler`, класс-наследник `Event` с readonly-свойствами, возврат `EventResult` с типами `SUCCESS`, `ERROR`, `UNDEFINED`.
- Не покрывает: отправку события и регистрацию обработчиков.
- Смежное — `@docs/framework/events/event-basics.md`, `@docs/framework/events/event-handlers.md`.

## Как выбрать

- Событие уведомляет о факте — `EventResult::SUCCESS`.
- Событие «до» должно запретить операцию — `EventResult::ERROR`.
- Обработчику не нужно влиять на логику — можно вернуть `null` или ничего.

## Параметры

- `make:event <Name> -m <module> --no-interaction` — создать класс события.
- `make:eventhandler <Name> --event-module=<module> --handler-module=<module>` — создать обработчик.
- `EventResult::SUCCESS` — успешный результат.
- `EventResult::ERROR` — ошибка, отменяющая операцию.
- `EventResult::UNDEFINED` — неопределенный результат.

## Пример

```php
namespace My\Helpdesk\Public\Event;

use Bitrix\Main\Event;

final class TicketClosedEvent extends Event
{
    public function __construct(
        public readonly int $ticketId,
        public readonly ?string $closeReason,
    )
    {
        parent::__construct(
            'my.helpdesk',
            'TicketClosed',
        );
    }
}
```

```php
final class TicketClosedEventHandler
{
    public static function handle(TicketClosedEvent $event): EventResult
    {
        $ticketId = $event->ticketId;
        $closeReason = $event->closeReason;

        // Обработка события

        return new EventResult(EventResult::SUCCESS);
    }
}
```

## Антипаттерны

### ❌ Обработчик без типа события в сигнатуре
**Почему плохо:** сгенерированный код не содержит полного имени класса, и без `use` тип разрешится неверно или вызовет ошибку.
**Как надо:** добавлять `use` для класса события или указывать полное имя в аргументе `handle()`.

### ❌ Возврат `EventResult::ERROR` из уведомляющего события
**Почему плохо:** ошибка в событии «после факта» отменяет уже выполненную операцию и вводит в заблуждение.
**Как надо:** возвращать ошибку только из событий «до» (`Before*`), а для уведомлений использовать `SUCCESS`.

## Чек-лист

- [ ] Класс события вызывает `parent::__construct()` с модулем и именем события?
- [ ] Обработчик типизирован классом события или содержит `use` для него?
- [ ] `EventResult::ERROR` возвращается только из событий «до»?
- [ ] Данные переданы readonly-свойствами, а не массивом параметров?
- [ ] Сгенерированный обработчик содержит полное имя класса события?

## Связанные разделы

- @docs/framework/events/event-basics.md — отправка события.
- @docs/framework/events/event-handlers.md — регистрация обработчиков.
- @docs/framework/console-commands/make-commands.md — генераторы кода.
