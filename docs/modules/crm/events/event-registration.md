---
title: "Регистрация обработчиков событий CRM"
description: "addEventHandler и addEventHandlerCompatible, регистрация в init.php и установщике модуля, снятие обработчика и выбор одного способа подключения."
ai_summary: "addEventHandlerCompatible сохраняет формат аргументов классического события, addEventHandler передает объект Event. Регистрация действует в текущем запросе. Для модуля используют установщик и unRegisterEventHandler."
tags: [bitrix, crm, events, registration, module]
---

# Регистрация обработчиков событий CRM

## Описание

Методы `addEventHandler()` и `addEventHandlerCompatible()` регистрируют обработчик в текущем PHP-запросе. Код в `init.php` выполняет такую регистрацию при подключении общего окружения сайта. Не добавляйте регистрацию внутри самого обработчика.

Для расширения в собственном модуле вынесите обработчик в автозагружаемый класс. В установщике вызовите `registerEventHandlerCompatible()` для классического события или `registerEventHandler()` для события с объектом `Event`. Передайте модуль-источник `crm`, имя события, ID своего модуля, класс и метод. При удалении модуля вызовите `unRegisterEventHandler()` с теми же данными.

Выберите один способ подключения обработчика. Регистрация одной логики через установщик и через `init.php` приведет к повторному выполнению. Для временной подписки сохраните идентификатор, который вернул `addEventHandler()` или `addEventHandlerCompatible()`, и передайте его в `removeEventHandler()` вместе с модулем и именем события.

Если код выполняется в длительно работающем процессе, регистрация из нового запроса не повлияет на уже запущенный процесс: его нужно перезапустить.

## Границы

- Покрывает: `addEventHandler()`, `addEventHandlerCompatible()`, регистрацию в `init.php` и установщике модуля, снятие обработчика.
- Не покрывает: конкретные события CRM с их аргументами и выбор точки расширения.
- Смежное — `@docs/modules/crm/events/before-save-events.md`: обработчик до записи; `@docs/framework/events/event-basics.md`: регистрация событий Framework.

## Как выбрать

- Если обработчик ожидает классические аргументы — `addEventHandlerCompatible()`.
- Если обработчик работает с объектом `Event` — `addEventHandler()`.
- Если логика лежит в собственном модуле — регистрация в установщике и `unRegisterEventHandler()`.

## Параметры

- `addEventHandlerCompatible($module, $event, $handler)` — классические аргументы;
- `addEventHandler($module, $event, $handler)` — объект `Bitrix\Main\Event`;
- `removeEventHandler($module, $event, $handlerId)` — снятие подписки;
- `registerEventHandlerCompatible()` / `registerEventHandler()` — регистрация из установщика;
- `unRegisterEventHandler()` — снятие при удалении модуля.

## Пример

```php
use Bitrix\Main\EventManager;

$eventManager = EventManager::getInstance();
$handlerId = $eventManager->addEventHandlerCompatible(
    'crm',
    'OnBeforeCrmDealUpdate',
    $normalizeDealTitle
);

// Временная подписка: снимаем после выполнения сценария
$eventManager->removeEventHandler('crm', 'OnBeforeCrmDealUpdate', $handlerId);
```

## Антипаттерны

### ❌ Регистрация обработчика внутри самого обработчика
**Почему плохо:** подписка добавляется при каждом вызове, и обработчик начинает выполняться многократно.
**Как надо:** регистрировать в `init.php` или установщике модуля.

### ❌ Двойная регистрация через установщик и `init.php`
**Почему плохо:** одна и та же логика выполнится дважды, что приведет к дублям действий.
**Как надо:** выбрать один способ подключения.

### ❌ Смешивание `addEventHandler()` и классических аргументов
**Почему плохо:** `addEventHandler()` передает объект `Event`, и обработчик, ожидающий массив по ссылке, не получит данные.
**Как надо:** использовать `addEventHandlerCompatible()` для классических событий.

## Чек-лист

- [ ] Выбран один способ регистрации: `init.php` или установщик модуля?
- [ ] Обработчик не регистрируется внутри самого обработчика?
- [ ] Для классического события использован `addEventHandlerCompatible()`?
- [ ] При удалении модуля вызывается `unRegisterEventHandler()` с теми же данными?
- [ ] Временная подписка снимается по сохраненному ID?

## Связанные разделы

- @docs/modules/crm/events/before-save-events.md — обработчик до записи.
- @docs/modules/crm/events/smart-process-events.md — события динамических элементов.
- @docs/framework/events/event-basics.md — регистрация событий Framework.
