---
title: "Связывание и отвязка через RelationManager"
description: "bindItems, areItemsBound и unbindItems: коды ошибок, обход операции потомка и влияние на историю, события и автоматизацию."
ai_summary: "bindItems создает связь по ItemIdentifier, areItemsBound проверяет ее наличие. Метод не проверяет права и для части связей пишет привязку напрямую, без истории и событий. Для клиентских полей используют операцию потомка."
tags: [bitrix, crm, relations, relationmanager, binditems]
---

# Связывание и отвязка через RelationManager

## Описание

Метод `bindItems($parent, $child)` объекта `RelationManager` создает связь двух элементов по их `ItemIdentifier`. Метод `areItemsBound($parent, $child)` возвращает `true`, если связь уже есть. Оба метода работают для любой пары типов, у которой существует связь типов.

Метод `bindItems()` не проверяет права пользователя. Для части связей, например «контакт — сделка» и «сделка — смарт-процесс», он записывает привязку напрямую, без операции изменения потомка. Такая запись не попадает в историю изменений и не запускает события и автоматизацию изменения элемента. Для клиентских полей и родителя смарт-процесса используйте операцию потомка.

Используйте `bindItems()` в доверенном серверном коде, который сам проверил права и не зависит от связанных действий операции. В пользовательской связи типов метод заменяет прежнего родителя того же типа, как и запись поля `PARENT_ID_*`.

Метод `unbindItems($parent, $child)` удаляет связь и тоже не проверяет права. Для части связей он удаляет привязку напрямую, без операции потомка, записи в историю изменений, событий и автоматизации.

## Границы

- Покрывает: `bindItems()`, `areItemsBound()`, `unbindItems()` и коды ошибок связывания и отвязки.
- Не покрывает: родителя смарт-процесса и идентификаторы элементов.
- Смежное — `@docs/modules/crm/relations/smart-process-parent.md`: родитель смарт-процесса; `@docs/modules/crm/relations/identifiers.md`: идентификаторы.

## Как выбрать

- Если нужны история, события и автоматизация — менять связь операцией потомка; `bindItems()` только в доверенном коде.
- Если связь уже есть — проверять `areItemsBound()` до вызова.

## Параметры

- `bindItems($parent, $child)` — создать связь, возвращает `Bitrix\Main\Result`;
- `areItemsBound($parent, $child)` — есть ли связь;
- `unbindItems($parent, $child)` — удалить связь;
- `ERROR_CODE_BIND_ITEMS_TYPES_NOT_BOUND` — типы не связаны;
- `ERROR_CODE_BIND_ITEMS_ITEMS_ALREADY_BOUND` — элементы уже связаны;
- `ERROR_CODE_UNBIND_ITEMS_ITEMS_NOT_BOUND`, `ERROR_CODE_UNBIND_ITEMS_TYPES_NOT_BOUND` — ошибки отвязки.

## Пример

Свяжите сделку `$dealIdentifier` и элемент смарт-процесса `$itemIdentifier`, если связи еще нет.

```php
$relationManager = \Bitrix\Crm\Service\Container::getInstance()->getRelationManager();
if (!$relationManager->areItemsBound($dealIdentifier, $itemIdentifier))
{
    $result = $relationManager->bindItems($dealIdentifier, $itemIdentifier);
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

После успешного вызова метод `areItemsBound()` возвращает `true`. В обоих методах первым аргументом передайте родителя, вторым — потомка.

## Антипаттерны

### ❌ `bindItems()` для клиентских полей
**Почему плохо:** прямая запись не попадает в историю изменений и не запускает события и автоматизацию, поэтому карточка и интеграции не узнают об изменении.
**Как надо:** менять клиентские поля через `bindContacts()`, `set()` и операцию потомка.

### ❌ `bindItems()` без собственной проверки прав
**Почему плохо:** метод не проверяет права пользователя, поэтому доверенный код может создать связь с недоступной записью.
**Как надо:** проверять доступ до вызова и использовать метод только в доверенном коде.

### ❌ Повторный `bindItems()` без `areItemsBound()`
**Почему плохо:** для уже связанных элементов метод вернет ошибку `ERROR_CODE_BIND_ITEMS_ITEMS_ALREADY_BOUND`.
**Как надо:** проверять `areItemsBound()` перед вызовом.

## Чек-лист

- [ ] Проверено, что связь типов существует?
- [ ] Клиентские поля изменяются операцией потомка, а не `bindItems()`?
- [ ] Права проверены до вызова `bindItems()`?
- [ ] `areItemsBound()` вызван перед повторным связыванием?
- [ ] Учтено, что отвязка тоже не запускает события?

## Связанные разделы

- @docs/modules/crm/relations/smart-process-parent.md — привязка родителя.
- @docs/modules/crm/relations/identifiers.md — `ItemIdentifier` и `RelationIdentifier`.
- @docs/modules/crm/items/delete-item.md — последствия удаления для связей.
