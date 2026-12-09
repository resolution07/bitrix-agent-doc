---
title: "Поиск связанных элементов CRM"
description: "Фильтры по клиенту и родителю, CONTACT_BINDINGS.CONTACT_ID, PARENT_ID_<entityTypeId> и RelationManager: getParentElements, getChildElements, getElements."
ai_summary: "Потомков находят фильтром по полю связи: =COMPANY_ID, =CONTACT_BINDINGS.CONTACT_ID, =PARENT_ID_<entityTypeId>. RelationManager собирает связанные элементы всех типов, но не учитывает права и не загружает данные."
tags: [bitrix, crm, relations, filter, relationmanager]
---

# Поиск связанных элементов CRM

## Описание

Чтобы получить сделки контакта или элементы смарт-процесса одной сделки, выберите элементы потомка с фильтром по полю связи:

- `=COMPANY_ID` — элементы с указанной компанией;
- `=CONTACT_BINDINGS.CONTACT_ID` — элементы, к которым привязан указанный контакт, в том числе как дополнительный;
- `=PARENT_ID_<entityTypeId родителя>` — элементы смарт-процесса с указанным родителем.

Фильтр `CONTACT_ID` находит только элементы, где контакт основной. Для поиска по всем контактам используйте `CONTACT_BINDINGS.CONTACT_ID`.

Если набор типов заранее неизвестен, используйте `RelationManager`. Его методы принимают `ItemIdentifier` и возвращают массив объектов `ItemIdentifier`:

- `getParentElements($child)` — родители элемента по всем связям, где его тип указан как потомок;
- `getChildElements($parent)` — потомки элемента по всем связям, где его тип указан как родитель;
- `getElements($identifier)` — родители и потомки без повторов.

Методы не учитывают права пользователя и не загружают данные элементов. Они возвращают только тип и ID, которые дают `getEntityTypeId()` и `getEntityId()`.

## Границы

- Покрывает: фильтры `=COMPANY_ID`, `=CONTACT_BINDINGS.CONTACT_ID`, `=PARENT_ID_<entityTypeId>` и методы `RelationManager`.
- Не покрывает: чтение клиента элемента и виды связей типов.
- Смежное — `@docs/modules/crm/relations/read-client.md`: чтение клиента; `@docs/modules/crm/relations/relation-types.md`: виды связей.

## Как выбрать

- Если нужны все контакты — фильтровать по `CONTACT_BINDINGS.CONTACT_ID`; `CONTACT_ID` находит только основной.
- Если набор типов неизвестен — `RelationManager`, иначе фильтр по полю связи.

## Параметры

- `'=CONTACT_BINDINGS.CONTACT_ID' => $contactId` — все контакты, включая дополнительные;
- `'=' . ParentFieldManager::getParentFieldName($parentTypeId) => $parentId` — родитель;
- `getChildElements($parentIdentifier)` — потомки по всем связям;
- `getParentElements($childIdentifier)` — родители по всем связям.

## Пример

Получите первые 50 сделок, в которых участвует контакт с ID `456`, и элементы смарт-процесса `$entityTypeId`, привязанные к сделке с ID `123`.

```php
$contactDeals = $dealFactory->getItemsFilteredByPermissions([
    'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID, \Bitrix\Crm\Item::FIELD_NAME_TITLE],
    'filter' => ['=CONTACT_BINDINGS.CONTACT_ID' => 456],
    'order' => [\Bitrix\Crm\Item::FIELD_NAME_ID => 'ASC'],
    'limit' => 50,
], $userId);

$itemFactory = \Bitrix\Crm\Service\Container::getInstance()->getFactory($entityTypeId);
if ($itemFactory === null)
{
    throw new \RuntimeException('Смарт-процесс не найден');
}

$parentField = \Bitrix\Crm\Service\ParentFieldManager::getParentFieldName(\CCrmOwnerType::Deal);
$dealChildren = $itemFactory->getItemsFilteredByPermissions([
    'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID, \Bitrix\Crm\Item::FIELD_NAME_TITLE],
    'filter' => ['=' . $parentField => 123],
    'order' => [\Bitrix\Crm\Item::FIELD_NAME_ID => 'ASC'],
], $userId);
```

Поле `PARENT_ID_2` появляется у смарт-процесса только после связи его типа со сделками. Перед выборкой проверьте связь методом `areTypesBound()`.

Сбор потомков всех типов:

```php
$container = \Bitrix\Crm\Service\Container::getInstance();
$identifiers = $container->getRelationManager()->getChildElements(
    new \Bitrix\Crm\ItemIdentifier(\CCrmOwnerType::Deal, 123)
);

$idsByType = [];
foreach ($identifiers as $identifier)
{
    $idsByType[$identifier->getEntityTypeId()][] = $identifier->getEntityId();
}
```

## Антипаттерны

### ❌ Фильтр `CONTACT_ID` для поиска по всем контактам
**Почему плохо:** поле хранит только основной контакт, поэтому элементы с дополнительными контактами не попадут в выборку.
**Как надо:** фильтровать по `CONTACT_BINDINGS.CONTACT_ID`.

### ❌ Вывод результатов `RelationManager` без проверки прав
**Почему плохо:** методы не учитывают права и возвращают идентификаторы недоступных элементов.
**Как надо:** отбирать найденные ID через `getItemsFilteredByPermissions()`.

### ❌ Ожидание данных элемента от `RelationManager`
**Почему плохо:** методы возвращают только тип и ID и не загружают поля.
**Как надо:** после сбора идентификаторов получать элементы фабрикой.

## Чек-лист

- [ ] Для поиска по всем контактам используется `CONTACT_BINDINGS.CONTACT_ID`?
- [ ] Перед фильтром по `PARENT_ID_*` проверена связь через `areTypesBound()`?
- [ ] Результаты `RelationManager` отобраны через `getItemsFilteredByPermissions()`?
- [ ] После `RelationManager` данные элементов загружены фабрикой?
- [ ] Выборка ограничена `limit`?

## Связанные разделы

- @docs/modules/crm/relations/read-client.md — чтение клиента элемента.
- @docs/modules/crm/relations/relation-types.md — виды связей.
- @docs/modules/crm/relations/smart-process-parent.md — родитель смарт-процесса.
