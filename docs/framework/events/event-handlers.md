---
title: "Регистрация обработчиков событий"
description: "EventManager: registerEventHandler и unRegisterEventHandler для постоянной регистрации, addEventHandler для текущего запроса, режим совместимости и init.php."
ai_summary: "Обработчики регистрируют через EventManager::registerEventHandler() при установке модуля, они хранятся в базе. addEventHandler() действует только в текущем запросе. Для старых событий используют registerEventHandlerCompatible() и addEventHandlerCompatible()."
tags: [bitrix, events, eventmanager, init.php, compatibility]
---

# Регистрация обработчиков событий

## Описание

Чтобы обработчики начали работать, их нужно зарегистрировать. Используйте для этого объект `Bitrix\Main\EventManager` и его метод `registerEventHandler`.

Регистрируйте обработчики один раз при установке модуля. Они хранятся в базе данных. При удалении модуля удаляйте обработчики с помощью метода `unRegisterEventHandler`.

Есть также способ добавить обработчик динамически через метод `addEventHandler`. Он добавляет обработчик только на время текущего запроса и не сохраняет регистрацию в базе данных. Для обработчиков модуля используйте постоянную регистрацию при установке. Для кода конкретного проекта можно регистрировать обработчики в `init.php` при каждом подключении пролога.

Файл `/local/php_interface/init.php` ядро подключает до события `OnPageStart`. В файле добавьте проверку `B_PROLOG_INCLUDED`, чтобы исключить прямой вызов.

Для событий классического API с аргументами по ссылке используйте метод `addEventHandlerCompatible`. Параметр с `&` сохраняет изменения в исходном массиве. Возврат `false` отменяет операцию.

## Границы

- Покрывает: `EventManager::registerEventHandler()`, `unRegisterEventHandler()`, `addEventHandler()`, режим совместимости и регистрацию в `init.php`.
- Не покрывает: отправку событий и перечень системных событий.
- Смежное — `@docs/framework/events/event-basics.md`, `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Обработчик принадлежит модулю — постоянная регистрация при установке.
- Код относится к конкретному проекту — регистрация в `init.php` при каждом запросе.
- Событие старое, с аргументами по ссылке — `addEventHandlerCompatible()` или `registerEventHandlerCompatible()`.

## Параметры

- `registerEventHandler(fromModuleId, eventType, toModuleId, toClass, toMethod)` — постоянная регистрация.
- `unRegisterEventHandler(...)` — удаление регистрации.
- `addEventHandler(fromModuleId, eventType, callback)` — обработчик на текущий запрос.
- `addEventHandlerCompatible(...)` — обработчик старого события с аргументами по ссылке.
- `registerEventHandlerCompatible(...)` — постоянная регистрация для старого события.

## Пример

```php
\Bitrix\Main\EventManager::getInstance()->registerEventHandler(
    fromModuleId: 'my.helpdesk',
    eventType: 'BeforeTicketClose',
    toModuleId: 'my.helpdesk',
    toClass: My\Helpdesk\Internals\Integration\My\Helpdesk\EventHandler\BeforeTicketCloseEventHandler::class,
    toMethod: 'handle',
);
```

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandlerCompatible(
    'iblock',
    'OnBeforeIBlockElementAdd',
    static function (array &$fields): bool
    {
        $fields['NAME'] = trim((string)($fields['NAME'] ?? ''));

        if ($fields['NAME'] === '')
        {
            global $APPLICATION;

            $APPLICATION->ThrowException('Укажите название элемента.');

            return false;
        }

        return true;
    },
);
```

## Антипаттерны

### ❌ Постоянная регистрация через `addEventHandler()` в `init.php`
**Почему плохо:** обработчик регистрируется на каждом хите заново, а при отключении `init.php` бесследно исчезает.
**Как надо:** для модуля регистрировать обработчик при установке через `registerEventHandler()`.

### ❌ Отсутствие `unRegisterEventHandler()` при удалении модуля
**Почему плохо:** в базе остаются записи об обработчиках несуществующего класса, и система пишет ошибки при каждом событии.
**Как надо:** удалять регистрацию в деинсталляторе модуля.

## Исключения и legacy

- `addEventHandlerCompatible()` и `registerEventHandlerCompatible()` — путь для старых событий с аргументами по ссылке; в новом коде используйте `registerEventHandler()`.
- Регистрация через `addEventHandler()` в `init.php` допустима только для кода проекта, но не как постоянная регистрация модуля.

## Чек-лист

- [ ] Обработчик модуля зарегистрирован через `registerEventHandler()`, а не `addEventHandler()` в `init.php`?
- [ ] В деинсталляторе вызывается `unRegisterEventHandler()`?
- [ ] В `/local/php_interface/init.php` есть проверка `B_PROLOG_INCLUDED`?
- [ ] Для старого события используется `*Compatible`-метод?
- [ ] Регистрация выполняется один раз, а не на каждом запросе?

## Связанные разделы

- @docs/framework/events/event-basics.md — отправка событий.
- @docs/framework/request-lifecycle/prolog-before.md — подключение `init.php`.
- @docs/orm/entity-operations/events-and-handlers.md — события ORM.
