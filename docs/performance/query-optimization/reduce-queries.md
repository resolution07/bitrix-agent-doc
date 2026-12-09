---
title: "Оптимизация запросов: меньше запросов"
description: "Как уменьшить количество запросов к базе данных в Bitrix Framework: групповая выборка вместо запросов в цикле, подготовка ID и сборка результата."
ai_summary: "Оптимизация запросов ускоряет сайт и снижает нагрузку на сервер. Главный прием — не обращаться к базе в цикле, а собрать идентификаторы, выполнить один запрос через GetList или ElementTable::getList и разложить результат по ключам."
tags: [bitrix, performance, database, sql, getlist, optimization]
---

# Оптимизация запросов: меньше запросов

## Описание

Оптимизация запросов к базе данных ускоряет работу сайта, снижает нагрузку на сервер и помогает избежать сбоев при высокой посещаемости. Даже небольшие улучшения могут значительно повысить производительность.

Примеры выполняются в контексте загруженного ядра. Перед работой с элементами инфоблока подключите модуль `iblock` через `Loader::includeModule()`:

```php
if (!\Bitrix\Main\Loader::includeModule('iblock'))
{
    throw new \RuntimeException('Модуль iblock недоступен');
}
```

Класс `Bitrix\Iblock\ElementTable` используйте для чтения базовых полей элементов. Для работы со свойствами нужен ORM-класс конкретного инфоблока.

Множественные запросы в цикле создают лишнюю нагрузку. Лучше собрать данные заранее и выполнить один запрос: сначала накапливают уникальные идентификаторы, затем читают результат одного запроса и раскладывают его по ключам.

## Границы

- Покрывает: сбор идентификаторов, одну выборку вместо запросов в цикле, раскладку результата по ключам в `GetList` и `ElementTable::getList`.
- Не покрывает: состав полей `select`, фильтры и пагинацию.
- Смежное — `@docs/performance/query-optimization/data-selection.md`, `@docs/performance/query-optimization/filters-and-pagination.md`.

## Как выбрать

- Если код работает с базовыми полями элементов — `ElementTable::getList()`.
- Если нужны свойства инфоблока — ORM-класс конкретного инфоблока.

## Параметры

- `$productIds` — массив уникальных идентификаторов товаров.
- `$productsById` — карта результатов по ключу `ID`.
- `filter['@ID']` — оператор ORM для выборки по списку идентификаторов.
- `select` — поля, которые нужно получить из базы.

## Пример

Запрос в цикле: для каждого товара в корзине код отдельно обращается к базе данных. Массив `$arResult['ORDERS']` содержит заказы, а `BASKET_ITEMS` — позиции корзины с идентификаторами товаров в `PRODUCT_ID`.

```php
foreach ($arResult['ORDERS'] as $order)
{
    foreach ($order['BASKET_ITEMS'] as $item)
    {
        $rsEls = CIBlockElement::GetByID($item['PRODUCT_ID']); // Запрос в цикле
    }
}
```

Групповая выборка через классический API: код собирает уникальные ID товаров, читает результат одного запроса и добавляет названия в позиции корзины. Условие перед запросом исключает выборку с пустым списком ID.

```php
$productIds = [];

foreach ($arResult['ORDERS'] as $order)
{
    foreach ($order['BASKET_ITEMS'] as $item)
    {
        $productIds[] = (int)$item['PRODUCT_ID'];
    }
}

$productIds = array_values(array_unique($productIds));
$productsById = [];

if ($productIds !== [])
{
    $rsEls = CIBlockElement::GetList(
        [],
        ['ID' => $productIds],
        false,
        false,
        ['ID', 'NAME']
    );

    while ($product = $rsEls->Fetch())
    {
        $productsById[$product['ID']] = $product;
    }
}

foreach ($arResult['ORDERS'] as $orderKey => $order)
{
    foreach ($order['BASKET_ITEMS'] as $itemKey => $item)
    {
        $arResult['ORDERS'][$orderKey]['BASKET_ITEMS'][$itemKey]['PRODUCT_NAME'] =
            $productsById[$item['PRODUCT_ID']]['NAME'] ?? null;
    }
}
```

Для D7 замените блок выборки `CIBlockElement::GetList()` и чтения результата следующим кодом. Массивы `$productIds` и `$productsById` подготовьте как в предыдущем примере. Параметр `filter` с оператором `@ID` задает список идентификаторов, а `select` — поля результата:

```php
if ($productIds !== [])
{
    $result = \Bitrix\Iblock\ElementTable::getList([
        'select' => ['ID', 'NAME'],
        'filter' => ['@ID' => $productIds],
    ]);

    while ($product = $result->fetch())
    {
        $productsById[$product['ID']] = $product;
    }
}
```

## Антипаттерны

### ❌ Запрос к базе внутри цикла
**Почему плохо:** на сотне позиций корзины выполняется сотня запросов, время ответа растет линейно и появляется риск таймаута.
**Как надо:** собрать идентификаторы, выполнить один запрос с фильтром `@ID` и разложить результат по ключам.

### ❌ `CIBlockElement::GetByID()` для получения названий
**Почему плохо:** метод загружает все поля элемента, даже если нужно только название.
**Как надо:** `GetList()` или `ElementTable::getList()` с явным `select`.

## Исключения и legacy

- `CIBlockElement::GetByID()` в цикле — устаревший подход к получению названий; используйте одну выборку с фильтром `@ID`.

## Чек-лист

- [ ] В цикле нет обращений к базе — идентификаторы собираются заранее?
- [ ] Перед запросом проверяется, что список ID не пуст?
- [ ] Идентификаторы уникализированы через `array_unique()`?
- [ ] Результат разложен по ключу `ID` для доступа без повторных запросов?
- [ ] Выборка ограничена `select` и фильтром `@ID`?

## Связанные разделы

- @docs/performance/query-optimization/data-selection.md — выборка только нужных полей и связей.
- @docs/performance/query-optimization/filters-and-pagination.md — точные фильтры и лимиты.
- @docs/orm/orm-concepts/orm-and-entities.md — обзор ORM D7.
