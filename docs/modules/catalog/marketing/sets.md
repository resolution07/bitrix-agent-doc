---
title: "Комплекты и наборы рекомендаций"
description: "TYPE_SET и состав через CCatalogProductSet::add, получение и обновление ITEMS, набор TYPE_GROUP для рекомендаций и удаление связи."
ai_summary: "Комплект продается как составной товар: тип TYPE_SET и состав через CCatalogProductSet::add с ITEMS. Набор TYPE_GROUP описывает рекомендации и не меняет состав продажи. Обновление заменяет состав целиком, удаление возвращает товару обычный тип."
tags: [bitrix, catalog, sets, bundles, recommendations]
---

# Комплекты и наборы рекомендаций

## Описание

Класс `CCatalogProductSet` управляет двумя сценариями: комплектами товаров
и наборами рекомендаций. Комплект применяют, когда покупатель выбирает один
товар, а система учитывает несколько позиций в его составе: например,
«Рабочее место» включает стол, лампу и кресло.

**Создание комплекта.** Сначала создают обычный товар, затем меняют его тип
через `\Bitrix\Catalog\Model\Product::update()` на
`\Bitrix\Catalog\ProductTable::TYPE_SET`. После этого система ожидает
заполнения состава.

**Состав.** Задают через `CCatalogProductSet::add()` с типом `TYPE_SET`:
`ITEM_ID` — товар-комплект, `ITEMS` — товары состава с `QUANTITY` и `SORT`,
`ACTIVE` — активность. Ограничения: массив `ITEMS` не пустой, `ITEM_ID`
и вложенные товары — положительные числа, `QUANTITY` больше `0`, один товар
нельзя добавить дважды. В комплект можно включать товары и предложения.

**Набор рекомендаций.** Создают через `CCatalogProductSet::add()` с типом
`TYPE_GROUP`. Набор не меняет состав продаваемого товара и не требует смены
типа; его используют в блоке сопутствующих товаров.

**Получение и изменение.** `getAllSetsByProduct($productId, $type)` возвращает
массив комплектов или наборов. `update($setId, [...])` заменяет состав целиком:
элементы, которых нет в `ITEMS`, удаляются. `delete($setId)` удаляет связь;
при удалении комплекта товар возвращается к обычному типу.

## Границы

- Покрывает: `CCatalogProductSet` — `TYPE_SET`, `TYPE_GROUP`, `add()`, `getAllSetsByProduct()`, `update()`, `delete()` и состав `ITEMS`.
- Не покрывает: типы товарных записей и скидки.
- Типы товара — `@docs/modules/catalog/architecture/products.md`; скидки — `@docs/modules/catalog/marketing/discounts-coupons.md`.

## Как выбрать

- Покупатель получает составной товар — комплект `TYPE_SET` со сменой типа.
- Нужны только сопутствующие товары — набор рекомендаций `TYPE_GROUP`.

## Параметры

- `CCatalogProductSet::TYPE_SET` — комплект, `TYPE_GROUP` — набор.
- `ITEM_ID`, `ITEMS`, `ACTIVE` — основные параметры.
- `ITEMS[].ITEM_ID`, `QUANTITY`, `SORT` — состав.
- `getAllSetsByProduct()`, `update()`, `delete()` — чтение и изменение.

## Пример

```php
$setId = \CCatalogProductSet::add([
    'TYPE'    => \CCatalogProductSet::TYPE_SET,
    'ITEM_ID' => $productId,
    'ACTIVE'  => 'Y',
    'ITEMS'   => [
        [
            'ITEM_ID'  => $lampProductId,
            'QUANTITY' => 1,
            'SORT'     => 100,
        ],
        [
            'ITEM_ID'  => $chairProductId,
            'QUANTITY' => 1,
            'SORT'     => 200,
        ],
    ],
]);

if (!$setId)
{
    $errors = \CCatalogProductSet::getErrors();
    $message = $errors ? $errors[0]['text'] : 'Не удалось создать комплект';

    throw new \RuntimeException($message);
}
```

## Антипаттерны

### ❌ `TYPE_GROUP` для продаваемого комплекта
**Почему плохо:** набор описывает рекомендации и не участвует в продаже
как составной товар — корзина не получит состав.
**Как надо:** `TYPE_SET` для комплекта, `TYPE_GROUP` — для рекомендаций.

### ❌ Частичное обновление `ITEMS`
**Почему плохо:** `update()` заменяет состав целиком, поэтому неуказанные
товары удаляются из комплекта.
**Как надо:** передавать полный новый массив `ITEMS`.

### ❌ Один товар дважды в составе
**Почему плохо:** метод возвращает ошибку, и комплект не создается.
**Как надо:** объединять количество в одной строке состава.

## Чек-лист

- [ ] Для продаваемого комплекта задан `TYPE_SET`, а не `TYPE_GROUP`?
- [ ] Тип товара изменен на `ProductTable::TYPE_SET` до создания состава?
- [ ] При обновлении `ITEMS` передан целиком?
- [ ] Один товар не повторяется в составе дважды?
- [ ] `ITEM_ID` и вложенные товары положительные, а `QUANTITY` больше нуля?

## Связанные разделы

- @docs/modules/catalog/products/simple-product.md — создание товара.
- @docs/modules/catalog/marketing/discounts-coupons.md — скидки и купоны.
- @docs/modules/catalog/architecture/products.md — тип `TYPE_SET`.
