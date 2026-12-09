---
title: "Системные события и режим совместимости"
description: "Основные события Bitrix: OnPageStart, OnBeforeIBlockElementAdd, OnAfterUserAdd, события ORM. Старые события и функции GetModuleEvents, AddEventHandler."
ai_summary: "Событие выбирают по операции и моменту: OnPageStart для начала запроса, OnBeforeIBlockElementAdd для проверки полей, OnAfterUserAdd для действия после добавления. События ORM относятся к конкретному классу. Старые события обрабатывают в режиме совместимости."
tags: [bitrix, events, system-events, orm, compatibility]
---

# Системные события и режим совместимости

## Описание

Выбирайте событие по операции и моменту, когда нужно выполнить код.

| Событие | Модуль или источник | Когда срабатывает | Для чего использовать |
| --- | --- | --- | --- |
| `OnPageStart` | `main` | При начале выполняемой части пролога после подключения `init.php` | Выполнить код в начале обработки запроса |
| `OnBeforeIBlockElementAdd` | `iblock` | При проверке полей перед добавлением элемента через `CIBlockElement::Add` | Изменить поля элемента или запретить добавление |
| `OnAfterUserAdd` | `main` | При завершении попытки добавления пользователя через `CUser::Add` | Выполнить действие с учетом результата в поле `RESULT`, событие вызывается и при ошибке |
| `OnBeforeAdd`, `OnBeforeUpdate`, `OnBeforeDelete` | Класс ORM | При подготовке записи к добавлению, обновлению или удалению | Проверить данные или остановить операцию, а перед добавлением и обновлением — изменить поля |
| `OnAdd`, `OnUpdate`, `OnDelete` | Класс ORM | При выполнении операции перед SQL-запросом | Выполнить сопутствующую логику перед записью в базу данных |
| `OnAfterAdd`, `OnAfterUpdate`, `OnAfterDelete` | Класс ORM | При завершении успешной операции с записью | Выполнить связанное действие после изменения данных |

События ORM относятся к конкретному классу и операции с его данными. Они не заменяют события классического API, например `OnBeforeIBlockElementAdd`. Для событий ORM используйте класс `Bitrix\Main\ORM\EventManager` и объект `Bitrix\Main\ORM\Event`.

В продукте есть события в старом формате, например `OnBeforeUserAdd`. У них нет объекта `Bitrix\Main\Event`, и в обработчик передается произвольный набор аргументов. Для регистрации используйте `registerEventHandlerCompatible`. Если вы видите функции `GetModuleEvents`, `AddEventHandler`, `ExecuteModuleEvent`, `ExecuteModuleEventEx` — код работает со старыми событиями.

## Границы

- Покрывает: системные события `OnPageStart`, `OnBeforeIBlockElementAdd`, `OnAfterUserAdd`, события ORM и режим совместимости старых событий.
- Не покрывает: регистрацию обработчиков и создание собственных событий.
- Смежное — `@docs/framework/events/event-handlers.md`, `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Нужен код в начале запроса — `OnPageStart`.
- Нужно изменить поля или запретить добавление элемента — `OnBeforeIBlockElementAdd`.
- Нужна реакция после успешной записи ORM — `OnAfterAdd`, `OnAfterUpdate` или `OnAfterDelete`.
- Событие старого формата — `registerEventHandlerCompatible()` с аргументами по фактической сигнатуре.

## Параметры

- `OnPageStart` — начало запроса, без аргументов.
- `OnBeforeIBlockElementAdd` — массив полей элемента по ссылке, возврат `false` отменяет добавление.
- `OnAfterUserAdd` — результат операции в поле `RESULT`.
- `registerEventHandlerCompatible()` — регистрация обработчика старого события.

## Пример

```php
EventManager::getInstance()->addEventHandler(
    'main',
    'OnPageStart',
    static function (): void
    {
        $response = Context::getCurrent()->getResponse();
        $response->addHeader('X-Project', 'helpdesk');
    },
);
```

## Антипаттерны

### ❌ Ожидание объекта `Event` в старом событии
**Почему плохо:** старые события передают произвольный набор аргументов, поэтому типизированный параметр `Event` вызовет ошибку.
**Как надо:** использовать `registerEventHandlerCompatible()` и объявлять аргументы по фактической сигнатуре события.

### ❌ Использование `GetModuleEvents` в новом коде
**Почему плохо:** это устаревший API без объектов и типизации, он усложняет поддержку и тестирование.
**Как надо:** работать через `EventManager` и `Bitrix\Main\Event`.

## Исключения и legacy

- `GetModuleEvents`, `AddEventHandler`, `ExecuteModuleEvent`, `ExecuteModuleEventEx` — старый API событий без объектов и типизации; в новом коде используйте `EventManager` и `Bitrix\Main\Event`.
- События вида `OnBeforeUserAdd` не передают объект `Event`: их обрабатывают через `registerEventHandlerCompatible()` с произвольным набором аргументов.

## Чек-лист

- [ ] Событие выбрано по операции и моменту срабатывания?
- [ ] В обработчике старого события нет типизированного параметра `Event`?
- [ ] Для событий ORM используется `Bitrix\Main\ORM\EventManager`?
- [ ] В новом коде нет `GetModuleEvents` и `AddEventHandler`?
- [ ] `false` возвращается только из события «до»?

## Связанные разделы

- @docs/framework/events/event-handlers.md — регистрация обработчиков.
- @docs/orm/entity-operations/events-and-handlers.md — события ORM.
- @docs/framework/request-lifecycle/prolog-before.md — порядок пролога.
