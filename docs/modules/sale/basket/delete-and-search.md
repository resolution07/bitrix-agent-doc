---
title: "Удаление позиций и поиск в корзине"
description: "Удаление позиции, очистка корзины, поиск строк по товару и свойствам, получение позиции по внутреннему коду корзины."
ai_summary: "Позицию удаляют через BasketItem::delete() и сохраняют корзину. Очистка перебирает getBasketItems(). Поиск ведут через getExistsItems(), так как один PRODUCT_ID может встречаться несколько раз, или через getItemByBasketCode()."
tags: [bitrix, sale, basket, delete, search, basketcode]
---

# Удаление позиций и поиск в корзине

## Описание

Удаление меняет объект корзины в памяти; запись в базе изменится после `save()`. Не удаляйте строки корзины прямым запросом к `BasketTable`: объектная модель должна обработать удаление позиций, свойства, события и связанные проверки.

Если позиция уже входит в оформленный заказ, после `BasketItem::delete()` согласуйте отгрузки и оплаты, пересчитайте заказ и сохраните изменения через `$order->save()`.

Один `PRODUCT_ID` может встречаться в корзине несколько раз: если у строк разные свойства или код создает отдельные позиции через `USE_MERGE => 'N'`. Поэтому ищите строки через `getExistsItems()` и не считайте, что товар в корзине всегда один.

## Границы

- Покрывает: `BasketItem::delete()`, очистку корзины, `getExistsItems()` и `getItemByBasketCode()`.
- Не покрывает: свойства позиции и изменение корзины оформленного заказа.
- Свойства — `@docs/modules/sale/basket/item-properties.md`; корзина заказа — `@docs/modules/sale/orders/update/change-basket.md`.

## Как выбрать

- Поиск по товару и набору свойств — `getExistsItems()`.
- Поиск по внутреннему коду строки — `getItemByBasketCode()`.

## Параметры

- `BasketItem::delete()` — удалить позицию, возвращает `Result`.
- `Basket::getBasketItems()` — перебор всех позиций корзины.
- `Basket::getExistsItems($module, $productId, $properties)` — позиции с указанным модулем, товаром и набором свойств.
- `BasketItem::getBasketCode()` — внутренний код строки корзины.
- `Basket::getItemByBasketCode($code)` — получить позицию по внутреннему коду.

## Пример

Удаление позиции:

```php
$basketItem = $basket->getItemById($basketItemId);

if (!$basketItem)
{
    throw new \RuntimeException('Позиция корзины не найдена');
}

$deleteResult = $basketItem->delete();

if (!$deleteResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deleteResult->getErrorMessages()));
}

$basket->save();
```

Очистка корзины:

```php
foreach ($basket->getBasketItems() as $basketItem)
{
    $deleteResult = $basketItem->delete();

    if (!$deleteResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $deleteResult->getErrorMessages()));
    }
}

$basket->save();
```

Поиск позиций товара:

```php
$items = $basket->getExistsItems('catalog', $productId);

foreach ($items as $basketItem)
{
    echo $basketItem->getField('NAME') . ': ' . $basketItem->getQuantity() . "\n";
}
```

Получение позиции по коду:

```php
$basketCode = $basketItem->getBasketCode();
$sameBasketItem = $basket->getItemByBasketCode($basketCode);
```

## Антипаттерны

### ❌ Предположение, что товар в корзине один
**Почему плохо:** при разных свойствах или `USE_MERGE => 'N'` создается несколько строк, и часть количества останется без изменений.
**Как надо:** получать все строки через `getExistsItems()` и обрабатывать каждую.

### ❌ Удаление позиции прямым запросом к `BasketTable`
**Почему плохо:** не вызываются события, не очищаются свойства и связанные проверки.
**Как надо:** использовать `BasketItem::delete()` и сохранять корзину или заказ.

### ❌ Удаление позиции из отгруженного заказа
**Почему плохо:** состав отгрузки уже зафиксирован, и изменение корзины нарушает распределение товаров.
**Как надо:** сначала оформить возврат или отдельный сценарий изменения отгрузки.

## Чек-лист

- [ ] Удаление выполняется через `BasketItem::delete()`, а не запросом к `BasketTable`?
- [ ] После удаления вызывается `save()` корзины или заказа?
- [ ] Поиск учитывает несколько строк одного `PRODUCT_ID`?
- [ ] Для корзины заказа согласованы отгрузки и оплаты?
- [ ] Позиция отгруженного заказа не удаляется напрямую?

## Связанные разделы

- @docs/modules/sale/basket/item-properties.md — свойства позиции.
- @docs/modules/sale/basket/edit-items.md — изменение количества и цены.
- @docs/modules/sale/orders/update/change-basket.md — изменение корзины заказа.
