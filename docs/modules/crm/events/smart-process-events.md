---
title: "События смарт-процесса"
description: "onCrmDynamicItemAdd, onCrmDynamicItemUpdate, onCrmDynamicItemDelete и событие конкретного типа с суффиксом entityTypeId, параметры item и id."
ai_summary: "Фабрика динамических элементов отправляет события после добавления, изменения и удаления. Обработчик получает Item и id. Типовое событие добавляет к имени суффикс entityTypeId. Возврат false не отменяет запись."
tags: [bitrix, crm, smart-process, events, dynamic]
---

# События смарт-процесса

## Описание

Фабрика динамических элементов отправляет события после добавления, изменения и удаления. Обработчик получает объект `Bitrix\Main\Event`.

| Событие | Когда срабатывает |
|---|---|
| `onCrmDynamicItemAdd` | При выполнении действий после добавления динамического элемента |
| `onCrmDynamicItemUpdate` | При выполнении действий после изменения динамического элемента |
| `onCrmDynamicItemDelete` | При выполнении действий после удаления динамического элемента |

Каждое событие содержит параметр `item` с объектом `Bitrix\Crm\Item` и параметр `id` с ID элемента. При удалении берите ID из параметра `id`: отправитель сохраняет его из состояния до удаления, если текущий объект уже не возвращает ID.

После общего события фабрика отправляет событие для конкретного типа. Его имя состоит из общего имени, символа `_` и `entityTypeId`, например `onCrmDynamicItemUpdate_128`. Не используйте вместо него ID отдельного элемента или ID записи настроек типа.

События входят в действия после сохранения. Если эти действия отключены у операции или предыдущее действие вернуло ошибку, операция не отправляет событие. Для нескольких типов можно подписаться на общее событие и отбирать нужные элементы по `getEntityTypeId()`.

## Границы

- Покрывает: `onCrmDynamicItemAdd`, `onCrmDynamicItemUpdate`, `onCrmDynamicItemDelete`, суффикс `entityTypeId`, параметры `item` и `id`.
- Не покрывает: способы регистрации обработчиков и события готовых типов.
- Смежное — `@docs/modules/crm/events/event-registration.md`: способы регистрации; `@docs/modules/crm/smart-processes/type-vs-item.md`: различие идентификаторов.

## Как выбрать

- Если нужны элементы нескольких типов — общее событие с отбором по `getEntityTypeId()`.
- Если нужен один тип — событие с суффиксом `entityTypeId`.

## Параметры

- `$event->getParameter('item')` — объект `Item`;
- `$event->getParameter('id')` — ID элемента;
- `$item->getEntityTypeId()` — тип элемента;
- имя события — `onCrmDynamicItemUpdate_<entityTypeId>`.

## Пример

Подпишитесь только на обновление элементов выбранного смарт-процесса.

```php
use Bitrix\Crm\Item;
use Bitrix\Main\Event;
use Bitrix\Main\EventManager;

$entityTypeId = 128; // Замените идентификатором своего типа

EventManager::getInstance()->addEventHandler(
    'crm',
    'onCrmDynamicItemUpdate_' . $entityTypeId,
    static function (Event $event) use ($entityTypeId): void
    {
        $item = $event->getParameter('item');
        $itemId = (int)$event->getParameter('id');

        if (!$item instanceof Item || $itemId <= 0)
        {
            return;
        }

        if ($item->getEntityTypeId() !== $entityTypeId)
        {
            return;
        }

        error_log('CRM item updated: ' . $entityTypeId . '/' . $itemId);
    }
);
```

## Антипаттерны

### ❌ Возврат `false` для отмены записи
**Почему плохо:** отправитель этих событий не анализирует результаты обработчиков, и запись не отменится.
**Как надо:** добавлять действие операции до сохранения для обязательной проверки.

### ❌ Ожидание события `onBeforeCrmDynamicItemUpdate`
**Почему плохо:** фабрика `Dynamic` не отправляет такое событие, и обработчик никогда не выполнится.
**Как надо:** использовать `ACTION_BEFORE_SAVE` для проверки до записи.

### ❌ Суффикс из ID элемента вместо `entityTypeId`
**Почему плохо:** событие относится к типу, а не к записи, поэтому подписка не сработает.
**Как надо:** брать `entityTypeId` из настроек модуля.

## Чек-лист

- [ ] Имя события содержит `entityTypeId`, а не ID элемента?
- [ ] При удалении ID берется из параметра `id`?
- [ ] Возврат `false` не используется для отмены записи?
- [ ] Проверка до записи реализована действием `ACTION_BEFORE_SAVE`?

## Связанные разделы

- @docs/modules/crm/events/event-registration.md — способы регистрации.
- @docs/modules/crm/events/operation-actions.md — действия операции.
- @docs/modules/crm/smart-processes/type-vs-item.md — различие идентификаторов.
