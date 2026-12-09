---
title: "Получить элемент или список элементов"
description: "Методы getItem и getItems фабрики CRM, параметры выборки, получение карточек разных типов и подготовка ссылок через роутер."
ai_summary: "getItem($id, $fieldsToSelect) возвращает элемент или null, getItems($parameters) — массив объектов Item. Параметры filter, order, limit, offset и select повторяют ORM. Сами методы не отбирают записи по правам."
tags: [bitrix, crm, items, getitems, select]
---

# Получить элемент или список элементов

## Описание

Метод `Container::getFactory($entityTypeId)` возвращает фабрику типа. Метод фабрики `getItem($id, $fieldsToSelect = ['*'])` получает один элемент или `null`, если запись не найдена. По умолчанию он загружает все поля, второй аргумент ограничивает их набор. Для списка используйте `getItems($parameters = [])` с параметрами ORM `filter`, `order`, `limit`, `offset` и `select`. Метод возвращает массив объектов `Item`.

Если нужны все поля элемента для изменения, получите его отдельно через `getItem()`. При долгой обработке используйте условие по последнему ID из раздела о порционной обработке.

## Границы

- Покрывает: `getItem()`, `getItems()`, параметры `filter`, `order`, `limit`, `offset`, `select` и `getItemDetailUrl()`.
- Не покрывает: отбор по правам и порционную обработку больших списков.
- Смежное — `@docs/modules/crm/items/read-with-permissions.md`: чтение с правами; `@docs/modules/crm/items/process-in-batches.md`: порции.

## Как выбрать

- Если данные видит пользователь — `getItemsFilteredByPermissions()`; `getItems()` оставить доверенному коду.
- Если элемент нужен для изменения — получать его `getItem()`, а не брать из списка.

## Параметры

- `select` — поля для загрузки;
- `filter` — условия отбора;
- `order` — порядок записей;
- `limit` — размер порции;
- `offset` — число пропускаемых записей.

Методы `getItem()` и `getItems()` сами не отбирают записи по правам пользователя. Для списка, который должен соответствовать правам, вызовите `getItemsFilteredByPermissions($parameters, $userId)`.

## Пример

Получите первые 20 сделок с ID больше нуля и соберите их названия в массив `$dealData`.

```php
if (!\Bitrix\Main\Loader::includeModule('crm'))
{
    throw new \RuntimeException('Не удалось подключить модуль CRM');
}

$factory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($factory === null)
{
    throw new \RuntimeException('Фабрика сделок недоступна');
}

$deals = $factory->getItems([
    'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID, \Bitrix\Crm\Item::FIELD_NAME_TITLE],
    'filter' => ['>ID' => 0],
    'order' => ['ID' => 'ASC'],
    'limit' => 20,
]);

$dealData = [];
foreach ($deals as $deal)
{
    $dealData[] = [
        'id' => $deal->getId(),
        'title' => $deal->get(\Bitrix\Crm\Item::FIELD_NAME_TITLE),
    ];
}
```

Каждая строка массива содержит ключ `id` с ID сделки и ключ `title` с ее названием. Перед выводом данных в HTML экранируйте текстовые значения.

### Элементы разных типов

Если известны несколько пар «тип — ID», сгруппируйте ID по типам и сделайте одну выборку с проверкой прав для каждого типа. Метод `getItemDetailUrl()` формирует адрес карточки с учетом типа и направления и может вернуть `null`.

```php
$identifiers = [
    [\CCrmOwnerType::Deal, 123],
    [\CCrmOwnerType::Contact, 456],
];

$container = \Bitrix\Crm\Service\Container::getInstance();
$idsByType = [];
foreach ($identifiers as [$entityTypeId, $itemId])
{
    $idsByType[$entityTypeId][] = $itemId;
}

$cards = [];
foreach ($idsByType as $entityTypeId => $ids)
{
    $factory = $container->getFactory((int)$entityTypeId);
    if ($factory === null)
    {
        continue;
    }

    $items = $factory->getItemsFilteredByPermissions([
        'filter' => ['@ID' => array_unique($ids)],
    ], $userId);

    foreach ($items as $item)
    {
        $url = $container->getRouter()->getItemDetailUrl((int)$entityTypeId, $item->getId());
        $cards[$entityTypeId][$item->getId()] = [
            'title' => $item->getHeading(),
            'url' => $url === null ? null : (string)$url,
        ];
    }
}
```

## Антипаттерны

### ❌ Выборка без `limit`
**Почему плохо:** на большом портале выборка всех полей и записей приводит к нехватке памяти и таймауту.
**Как надо:** задавать `select` с нужными полями, `order` по ID и `limit`.

### ❌ Ожидание, что `getItems()` учтет права
**Почему плохо:** метод не добавляет фильтр прав, поэтому в список попадут недоступные записи.
**Как надо:** использовать `getItemsFilteredByPermissions()` с ID пользователя.

## Чек-лист

- [ ] У выборки задан `select` с нужными полями?
- [ ] Заданы `order` по `ID` и `limit`?
- [ ] Для пользовательского списка вызван `getItemsFilteredByPermissions()`?
- [ ] Для изменения элемент получен отдельным `getItem()`?
- [ ] Адрес карточки проверен на `null` после `getItemDetailUrl()`?

## Связанные разделы

- @docs/modules/crm/items/read-with-permissions.md — чтение с учетом прав.
- @docs/modules/crm/items/process-in-batches.md — порционная обработка.
- @docs/modules/crm/performance/optimize-reads.md — оптимизация выборок.
