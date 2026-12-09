---
title: "События записей Highload-блока"
description: "OnBeforeAdd, OnAdd, OnAfterAdd и аналогичные события изменения и удаления: параметры, момент вызова и отмена."
ai_summary: "OnBefore* позволяет изменить данные и отменить операцию. OnAdd, OnUpdate и OnDelete идут до SQL, но не отменяют ее. OnAfter* получает id и primary. События изменения передают только переданные fields и oldFields, удаление — oldFields."
tags: [bitrix, highloadblock, events, orm, onbeforeadd, onafteradd]
---

# События записей Highload-блока

## Описание

Динамический ORM-класс вызывает события при добавлении, изменении и удалении
записей. Обработчик может изменить данные до проверки пользовательских полей,
отменить операцию с ошибкой или выполнить связанное действие после сохранения.

События различаются назначением и параметрами: `OnBefore*` позволяет
нормализовать и проверить данные, `OnAfter*` — для действий после записи.
События изменения передают в `fields` только значения из вызова `update()`,
а `oldFields` содержит прежние значения скалярных полей.

| Событие | Когда срабатывает | Основные параметры | Можно отменить |
|---|---|---|---|
| `OnBeforeAdd` | До проверки пользовательских полей | `fields`, `object` | Да |
| `OnAdd` | После проверки, до SQL-записи | `fields`, `object` | Нет |
| `OnAfterAdd` | После успешного добавления | `id`, `primary`, `fields`, `object` | Нет |
| `OnBeforeUpdate` | До проверки полей | `primary`, `fields`, `oldFields`, `object` | Да |
| `OnUpdate` | После проверки, до SQL | `primary`, `fields`, `oldFields`, `object` | Нет |
| `OnAfterUpdate` | После успешного изменения | `primary`, `fields`, `oldFields`, `object` | Нет |
| `OnBeforeDelete` | После чтения записи, до удаления | `primary`, `oldFields` | Да |
| `OnDelete` | Непосредственно перед удалением | `primary`, `oldFields` | Нет |
| `OnAfterDelete` | После удаления и связанных значений | `primary`, `oldFields` | Нет |

## Границы

- Покрывает: события `OnBeforeAdd`, `OnAdd`, `OnAfterAdd` и аналоги для изменения и удаления, их параметры и возможность отмены.
- Не покрывает: изменение полей и отмену через `EventResult` и `EntityError`.
- Изменение и отмена — `@docs/modules/highloadblocks/events/modify-cancel.md`; права — `@docs/modules/highloadblocks/events/access.md`.

## Параметры

- `fields` — переданные или проверенные значения.
- `oldFields` — значения полей до изменения или удаления.
- `object` — ORM-объект записи, изменяемый только в `OnBefore*`.
- `primary` — массив с первичным ключом.
- `id` — идентификатор добавленной записи.

## Пример

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventManager;

$handlerId = EventManager::getInstance()->addEventHandler(
    $dataClass,
    DataManager::EVENT_ON_AFTER_ADD,
    static function (Event $event): void
    {
        $primary = $event->getParameter('primary');
        $recordId = (int)($primary['ID'] ?? 0);

        // Передайте идентификатор в журнал или фоновое задание проекта
    }
);
```

## Антипаттерны

### ❌ Отмена операции через `OnAdd`, `OnUpdate` или `OnDelete`
**Почему плохо:** эти события срабатывают до SQL-операции, но не могут отменить ее через `EventResult`.
**Как надо:** проверять условия и возвращать ошибку в соответствующем `OnBefore*`.

### ❌ Использование `fields` вместо `oldFields` при удалении
**Почему плохо:** события удаления не передают `fields`. Проверка состояния получит пустые данные.
**Как надо:** читать `oldFields`.

## Чек-лист

- [ ] Проверки, которые могут отменить операцию, размещены в `OnBefore*`?
- [ ] События удаления читают `oldFields`, а не `fields`?
- [ ] `object` изменяется только в обработчике `OnBefore*`?
- [ ] Идентификатор добавленной записи берется из `id` или `primary` в `OnAfterAdd`?
- [ ] Обработчик зарегистрирован на динамическом классе данных?

## Связанные разделы

- @docs/modules/highloadblocks/events/modify-cancel.md — изменение и отмена.
- @docs/modules/highloadblocks/events/access.md — права доступа.
- @docs/modules/highloadblocks/records/write.md — операции с записями.
- @docs/orm/entity-operations/events-and-handlers.md — общие события ORM.
