---
title: "Элементы смарт-процесса: создание и поиск"
description: "Фабрика динамического типа, создание элемента с CATEGORY_ID и XML_ID, поиск по внешнему идентификатору и подписка на события типа."
ai_summary: "Элементы смарт-процесса читают и сохраняют через фабрику типа так же, как сделки. CATEGORY_ID есть всегда, стадия — только при включенных стадиях. Внешний ключ хранят в XML_ID, а дубли отклоняют."
tags: [bitrix, crm, smart-process, items, xmlid]
---

# Элементы смарт-процесса: создание и поиск

## Описание

Элементы смарт-процесса читают, создают, изменяют и удаляют через фабрику типа так же, как элементы готовых типов. Метод `Container::getFactory($entityTypeId)` возвращает объект `Bitrix\Crm\Service\Factory\Dynamic`. Порядок проверки прав, запуска операции и обработки результата не отличается от общего.

При записи полей элемента учитывайте особенности смарт-процесса:

- поле `CATEGORY_ID` есть у каждого смарт-процесса, даже если несколько направлений выключены; задайте направление по умолчанию из `getDefaultCategory()` или другое направление типа;
- поле стадии есть, только если включена настройка `IS_STAGES_ENABLED`; метод `setStartStageIdPermittedForUser()` записывает первую доступную пользователю стадию и возвращает ее строковый код или `null`;
- поле `XML_ID` хранит внешний идентификатор элемента;
- если название не задано, CRM после сохранения подставляет название по умолчанию;
- поля клиента, товаров, наблюдателей и других возможностей доступны только при включенной настройке типа.

У смарт-процесса нет полей `ORIGINATOR_ID` и `ORIGIN_ID`. Внешний идентификатор записи храните в поле `XML_ID`. Метод `getItemsFilteredByPermissions()` с фильтром по `XML_ID` находит запись, созданную ранее из внешней системы, с учетом прав пользователя. CRM не проверяет уникальность `XML_ID`, поэтому ограничивайте выборку двумя записями и отклоняйте дубль.

Для реакции на изменение подпишитесь на событие `onCrmDynamicItemUpdate_<entityTypeId>`.

## Границы

- Покрывает: элементы через фабрику типа: `CATEGORY_ID`, `XML_ID`, `setStartStageIdPermittedForUser()`, `getItemsFilteredByPermissions()`.
- Не покрывает: настройки типа, привязку к родителю и события динамических элементов.
- Смежное — `@docs/modules/crm/smart-processes/type-settings.md`; `@docs/modules/crm/relations/smart-process-parent.md`.

## Как выбрать

- Внешний ключ из другой системы — храните его в `XML_ID`, полей `ORIGIN_ID` у типа нет.
- Нужна первая доступная стадия — `setStartStageIdPermittedForUser()`, нужна конкретная — задайте код явно.
- Ищете ранее созданную запись — фильтр по `XML_ID` с `limit` 2 и отклонением дубля.

## Параметры

- `getDefaultCategory()` — направление по умолчанию;
- `Item::FIELD_NAME_CATEGORY_ID`, `FIELD_NAME_XML_ID`, `FIELD_NAME_TITLE`;
- `setStartStageIdPermittedForUser($item, $userId)` — начальная стадия;
- `getItemsFilteredByPermissions(['filter' => ['=XML_ID' => $id], 'limit' => 2], $userId)` — поиск.

## Пример

Создайте заявку в направлении по умолчанию смарт-процесса `$entityTypeId` с внешним идентификатором `request-1001` и привязкой к сделке `$dealId`.

```php
use Bitrix\Crm\Item;
use Bitrix\Crm\Service\Container;
use Bitrix\Crm\Service\Context;
use Bitrix\Crm\Service\ParentFieldManager;

$factory = Container::getInstance()->getFactory($entityTypeId);
if ($factory === null)
{
    throw new \RuntimeException('Смарт-процесс не найден');
}

$defaultCategory = $factory->getDefaultCategory();
if ($defaultCategory === null)
{
    throw new \RuntimeException('У типа нет направления по умолчанию');
}

$item = $factory->createItem();
$item->set(Item::FIELD_NAME_TITLE, 'Заявка на ноутбук');
$item->set(Item::FIELD_NAME_XML_ID, 'request-1001');
$item->set(Item::FIELD_NAME_CATEGORY_ID, $defaultCategory->getId());
$item->set(ParentFieldManager::getParentFieldName(\CCrmOwnerType::Deal), $dealId);

if ($factory->isStagesEnabled())
{
    $stageId = $factory->setStartStageIdPermittedForUser($item, $userId);
    if ($stageId === null)
    {
        throw new \RuntimeException('Нет доступной начальной стадии');
    }
}

$context = (new Context())->setUserId($userId);
$result = $factory->getAddOperation($item, $context)->launch();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$itemId = $item->getId();
```

Поиск по внешнему идентификатору:

```php
$items = $factory->getItemsFilteredByPermissions([
    'filter' => ['=XML_ID' => 'request-1001'],
    'limit' => 2,
], $userId);

if (count($items) > 1)
{
    throw new \RuntimeException('Найдено несколько заявок с одним внешним идентификатором');
}

$item = $items[0] ?? null;
```

## Антипаттерны

### ❌ Хранение внешнего ключа в `ORIGIN_ID`
**Почему плохо:** у смарт-процесса нет полей `ORIGINATOR_ID` и `ORIGIN_ID`, поэтому значение не сохранится.
**Как надо:** использовать `XML_ID` и искать запись по нему.

### ❌ Создание элемента без `CATEGORY_ID`
**Почему плохо:** поле есть у каждого смарт-процесса, и без направления элемент получит неопределенную категорию.
**Как надо:** задавать направление из `getDefaultCategory()` или другое направление типа.

### ❌ Поиск по `XML_ID` без ограничения выборки
**Почему плохо:** CRM не гарантирует уникальность, и первый результат может оказаться дублем.
**Как надо:** ограничивать выборку и отклонять несколько совпадений.

## Чек-лист

- [ ] Внешний идентификатор записан в `XML_ID`, а не в `ORIGIN_ID`?
- [ ] `CATEGORY_ID` задан из `getDefaultCategory()` или другого направления типа?
- [ ] Поиск по `XML_ID` ограничен `limit`, и несколько совпадений отклоняются?
- [ ] `setStartStageIdPermittedForUser()` вызывается только при `isStagesEnabled()`?
- [ ] Результат операции проверяется через `isSuccess()`?

## Связанные разделы

- @docs/modules/crm/smart-processes/type-settings.md — доступные возможности.
- @docs/modules/crm/relations/smart-process-parent.md — привязка к родителю.
- @docs/modules/crm/events/smart-process-events.md — события динамических элементов.
