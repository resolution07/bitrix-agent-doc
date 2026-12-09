---
title: "Идентификаторы элементов и связей"
description: "ItemIdentifier и RelationIdentifier: создание по параметрам и по элементу, проверка формата значений и отличие от проверки существования записи."
ai_summary: "ItemIdentifier хранит пару «тип — ID» конкретного элемента, RelationIdentifier — пару типов «родитель — потомок». createByParams возвращает null при неверных значениях, но не подтверждает существование записи."
tags: [bitrix, crm, relations, itemidentifier, relationidentifier]
---

# Идентификаторы элементов и связей

## Описание

Числовой ID элемента уникален только внутри типа, поэтому элемент связи задают парой «тип — ID». Объект `Bitrix\Crm\ItemIdentifier` хранит эту пару для конкретного элемента. Объект `Bitrix\Crm\RelationIdentifier` хранит пару типов «родитель — потомок» и описывает связь между типами без конкретных элементов.

Конструктор `ItemIdentifier` выбрасывает исключение при неверном типе или ID меньше единицы. Если тип и ID пришли из запроса, приведите их к целому числу и создайте идентификатор методом `ItemIdentifier::createByParams($entityTypeId, $entityId)`. Метод возвращает `null` вместо исключения. Для загруженного элемента используйте `ItemIdentifier::createByItem($item)`.

## Границы

- Покрывает: `ItemIdentifier`, `RelationIdentifier`, `createByParams()`, `createByItem()` и проверку формата значений.
- Не покрывает: виды связей и связывание элементов через `RelationManager`.
- Смежное — `@docs/modules/crm/relations/relation-types.md`: виды связей; `@docs/modules/crm/relations/relation-manager-bind.md`: связывание.

## Как выбрать

- Если тип и ID пришли из запроса — `createByParams()` с проверкой `null`; конструктор только для доверенных значений.
- Если элемент уже загружен — `createByItem()`.

## Параметры

- `createByParams($entityTypeId, $entityId)` — `ItemIdentifier` или `null`;
- `createByItem($item)` — идентификатор загруженного элемента с ID категории;
- `new ItemIdentifier($entityTypeId, $entityId)` — конструктор с исключением при неверных данных;
- `new RelationIdentifier($parentEntityTypeId, $childEntityTypeId)` — пара типов;
- `getEntityTypeId()`, `getEntityId()` — значения идентификатора.

## Пример

Подготовьте идентификаторы сделки и элемента смарт-процесса.

```php
$dealIdentifier = \Bitrix\Crm\ItemIdentifier::createByParams(\CCrmOwnerType::Deal, 123);
$itemIdentifier = \Bitrix\Crm\ItemIdentifier::createByParams((int)$entityTypeId, (int)$itemId);
if ($dealIdentifier === null || $itemIdentifier === null)
{
    throw new \RuntimeException('Неверный тип или ID элемента');
}
```

Объекты `$dealIdentifier` и `$itemIdentifier` не подтверждают, что элементы существуют. Метод `createByParams()` проверяет только формат значений. Существование и доступ проверяет выборка с учетом прав.

## Антипаттерны

### ❌ Конструктор `ItemIdentifier` на данных запроса
**Почему плохо:** при неверном типе или нулевом ID конструктор выбрасывает исключение, и обработчик завершается с ошибкой вместо понятного отказа.
**Как надо:** использовать `createByParams()` и проверять результат на `null`.

### ❌ Трактовка идентификатора как подтверждения существования
**Почему плохо:** проверка формата не ищет запись и не проверяет наличие фабрики, поэтому дальнейшая операция может завершиться ошибкой.
**Как надо:** после создания идентификатора отбирать элемент через `getItemsFilteredByPermissions()` или `getItem()` и проверять результат.

### ❌ Передача типов в обратном порядке в `RelationIdentifier`
**Почему плохо:** первым аргументом должен идти тип родителя, вторым — потомка. Иначе проверка связи и привязка работают с неверной парой.
**Как надо:** соблюдать порядок «родитель — потомок» и проверять связь методом `areTypesBound()`.

## Чек-лист

- [ ] Данные запроса обработаны через `createByParams()`, а не конструктором?
- [ ] Результат `createByParams()` проверен на `null`?
- [ ] В `RelationIdentifier` первым передан тип родителя?
- [ ] Идентификатор не трактуется как подтверждение существования записи?
- [ ] Существование проверено выборкой или `getItem()`?

## Связанные разделы

- @docs/modules/crm/relations/relation-types.md — виды связей.
- @docs/modules/crm/relations/relation-manager-bind.md — связывание элементов.
- @docs/modules/crm/architecture/item-type-and-id.md — тип и ID элемента.
