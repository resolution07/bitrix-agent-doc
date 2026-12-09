---
title: "Товарные позиции CRM: подготовка и поля"
description: "Проверка поддержки товаров фабрикой, чтение getProductRows и поля строки ProductRow: ID, PRODUCT_ID, QUANTITY, MEASURE_CODE, SORT, XML_ID."
ai_summary: "Товарные позиции хранятся в коллекции ProductRow у элемента. Доступность проверяют через isLinkWithProductsEnabled и наличие FIELD_NAME_PRODUCTS. ID строки и PRODUCT_ID решают разные задачи."
tags: [bitrix, crm, product-rows, products, item]
---

# Товарные позиции CRM: подготовка и поля

## Описание

Товарная позиция хранит условия продажи в конкретном элементе CRM. В ней находятся товар, количество, цена, скидка и налог. Для работы с позициями используйте коллекцию объектов `Bitrix\Crm\ProductRow` у элемента `Bitrix\Crm\Item`. Изменения сохраняйте через операцию фабрики элемента.

Один товар каталога может встречаться в нескольких строках с разными условиями продажи. Поэтому ID товарной позиции и `PRODUCT_ID` решают разные задачи: по ID строки изменяют конкретную позицию, по `PRODUCT_ID` находят связанный товар или торговое предложение каталога.

Товары доступны у лидов, сделок, коммерческих предложений, счетов и смарт-процессов с включенной поддержкой товаров. Перед работой проверьте `Factory::isLinkWithProductsEnabled()` и наличие поля `Item::FIELD_NAME_PRODUCTS`. У контакта или компании такую коллекцию использовать нельзя.

## Границы

- Покрывает: `isLinkWithProductsEnabled()`, `FIELD_NAME_PRODUCTS`, `getProductRows()` и поля строки `ProductRow`.
- Не покрывает: изменение строк и расчет цен, скидок и налогов.
- Смежное — `@docs/modules/crm/product-rows/product-rows-modify.md`: изменение строк; `@docs/modules/crm/product-rows/product-row-prices.md`: цены.

## Как выбрать

- Если нужно адресовать строку — использовать `ID` позиции; для сопоставления во внешней системе — `XML_ID`.
- Если позиция без каталога — передавать `PRODUCT_ID => 0` и название в `PRODUCT_NAME`.

## Параметры

Метод `Item::getProductRows()` возвращает коллекцию позиций или `null`. Коллекция поддерживает перебор объектов `ProductRow`, а метод `ProductRow::toArray()` возвращает массив данных строки. Валюту берите у элемента через `getCurrencyId()`, отдельного поля валюты в строке нет.

| Поле | Тип | Описание |
|---|---|---|
| `ID` | `int` | ID товарной позиции CRM. Для новой строки не задавайте, CRM назначит его при сохранении |
| `OWNER_ID` | `int` | ID элемента CRM, которому принадлежит строка |
| `OWNER_TYPE` | `string` | Краткий код типа владельца. При изменении через `Item` CRM формирует привязку сама |
| `PRODUCT_ID` | `int` | ID товара или торгового предложения каталога. Значение `0` обозначает позицию без связи с каталогом |
| `PRODUCT_NAME` | `string` | Название в позиции. Если оно пустое и связанный товар существует, `getProductName()` получает название из элемента каталога |
| `QUANTITY` | `float` | Количество единиц. По умолчанию `1`, допускает дробное значение |
| `MEASURE_CODE` | `int` | Код единицы измерения из настроек каталога, не ID записи единицы |
| `MEASURE_NAME` | `string` | Обозначение единицы. CRM уточняет его при нормализации |
| `SORT` | `int` | Значение для упорядочивания позиций |
| `XML_ID` | `string` | Внешний идентификатор строки для сопоставления в интеграции |

При подготовке новой позиции через `Item` не задавайте `OWNER_ID` и `OWNER_TYPE`: CRM формирует привязку сама.

## Пример

Получите сделку с учетом прав, проверьте поддержку товаров и соберите строки в массив.

```php
$entityTypeId = \CCrmOwnerType::Deal;
$itemId = 123;
$container = \Bitrix\Crm\Service\Container::getInstance();
$factory = $container->getFactory($entityTypeId);
if ($factory === null || !$factory->isLinkWithProductsEnabled())
{
    throw new \RuntimeException('Тип CRM не поддерживает товары');
}

$items = $factory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $itemId],
], $userId);
$item = $items[0] ?? null;
if ($item === null || !$item->hasField(\Bitrix\Crm\Item::FIELD_NAME_PRODUCTS))
{
    throw new \RuntimeException('Элемент не найден или у него нет товарных позиций');
}

$currencyId = $item->getCurrencyId();
$rows = [];
foreach ($item->getProductRows() ?? [] as $productRow)
{
    $rows[] = $productRow->toArray();
}
```

## Антипаттерны

### ❌ Задание `OWNER_ID` и `OWNER_TYPE` у новой строки
**Почему плохо:** привязку строки к элементу CRM формирует операция, а ручные значения могут ее исказить.
**Как надо:** передавать только товар, количество, цену и другие условия продажи.

### ❌ Использование `PRODUCT_ID` как уникального ключа позиции
**Почему плохо:** один товар может находиться в нескольких строках с разными условиями, поэтому ключ не уникален.
**Как надо:** для адресации строки использовать `ID` позиции, а для интеграции — собственный `XML_ID`.

## Чек-лист

- [ ] Поддержка товаров проверена через `isLinkWithProductsEnabled()`?
- [ ] Поле `FIELD_NAME_PRODUCTS` присутствует у элемента?
- [ ] У новой строки не заданы `OWNER_ID` и `OWNER_TYPE`?
- [ ] `PRODUCT_ID` не используется как уникальный ключ позиции?
- [ ] Валюта взята у элемента через `getCurrencyId()`?

## Связанные разделы

- @docs/modules/crm/product-rows/product-row-prices.md — цены, скидки и налоги.
- @docs/modules/crm/product-rows/product-rows-modify.md — добавление и изменение строк.
- @docs/modules/crm/smart-processes/type-settings.md — включение товаров у смарт-процесса.
