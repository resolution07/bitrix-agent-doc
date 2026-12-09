---
title: "Изменение количества и цены позиции"
description: "Изменение количества товара, установка собственной цены и получение цен позиции корзины через методы BasketItem."
ai_summary: "Количество меняют через BasketItem::setField('QUANTITY') с последующим refresh одной позиции. Собственная цена требует CUSTOM_PRICE = 'Y' и заполнения PRICE и CURRENCY; для позиции заказа поле PRICE дополнительно помечают пользовательским."
tags: [bitrix, sale, basket, quantity, price, customprice]
---

# Изменение количества и цены позиции

## Описание

Состав корзины меняют через объект `BasketItem`: обновляют количество, задают собственную цену, добавляют свойства или удаляют строку. После изменения сохраните корзину через `Basket::save()`.

Если позиция уже входит в заказ, выполните связанный пересчет и сохраните заказ через `Order::save()`.

Количество должно быть больше нуля. Если передать ноль или отрицательное число и затем сохранить корзину, проверка позиции вернет ошибку.

## Границы

- Покрывает: `setField('QUANTITY')`, `CUSTOM_PRICE`, `PRICE`, `CURRENCY`, `markFieldCustom()` и методы чтения цен.
- Не покрывает: удаление и поиск позиций, итоги и скидки корзины.
- Удаление — `@docs/modules/sale/basket/delete-and-search.md`; итоги — `@docs/modules/sale/basket/totals-and-discounts.md`.

## Как выбрать

- Обычный товар каталога — цену, валюту и НДС заполняет провайдер.
- Собственная логика цены — `CUSTOM_PRICE = 'Y'` с `PRICE` и `CURRENCY`.
- Позиция заказа — дополнительно `markFieldCustom('PRICE')`.

## Параметры

- `$basketItemId` — идентификатор позиции корзины из таблицы `b_sale_basket`.
- `QUANTITY` — новое количество товара.
- `CUSTOM_PRICE` — `Y` включает собственную цену, `N` отключает; по умолчанию `N`.
- `PRICE` — цена позиции после расчета или собственная цена.
- `BASE_PRICE` — базовая цена единицы до скидки.
- `DISCOUNT_PRICE` — сумма скидки на единицу.
- `VAT_INCLUDED` — признак включения НДС, строковое значение `Y` или `N`.

## Пример

Изменение количества:

```php
$siteId = 's1';
$basketItemId = 789;

$basket = \Bitrix\Sale\Basket::loadItemsForFUser(
    \Bitrix\Sale\Fuser::getId(),
    $siteId
);

$basketItem = $basket->getItemById($basketItemId);

if (!$basketItem)
{
    throw new \RuntimeException('Позиция корзины не найдена');
}

$quantityResult = $basketItem->setField('QUANTITY', 3);

if (!$quantityResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $quantityResult->getErrorMessages()));
}

$refreshResult = $basket->refresh(
    \Bitrix\Sale\Basket\RefreshFactory::createSingle($basketItem->getBasketCode())
);

if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$basket->save();
```

Собственная цена:

```php
$priceResult = $basketItem->setFields([
    'CUSTOM_PRICE' => 'Y',
    'PRICE' => 1500.00,
    'CURRENCY' => 'RUB',
]);

if (!$priceResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $priceResult->getErrorMessages()));
}

$basket->save();
```

Для позиции корзины заказа дополнительно пометьте поле как пользовательское:

```php
$basketItem->markFieldCustom('PRICE');
$priceResult = $basketItem->setField('PRICE', 1500.00);
```

Получение цен позиции:

```php
$priceData = [
    'PRICE' => $basketItem->getPrice(),
    'PRICE_WITH_VAT' => $basketItem->getPriceWithVat(),
    'BASE_PRICE' => $basketItem->getBasePrice(),
    'BASE_PRICE_WITH_VAT' => $basketItem->getBasePriceWithVat(),
    'DISCOUNT_PRICE' => $basketItem->getDiscountPrice(),
    'VAT_INCLUDED' => $basketItem->getField('VAT_INCLUDED') === 'Y',
    'CURRENCY' => $basketItem->getField('CURRENCY'),
];
```

Методы `getPriceWithVat()` и `getBasePriceWithVat()` возвращают цену с учетом НДС по настройкам позиции.

## Антипаттерны

### ❌ Прямое изменение `PRICE` обычного товара каталога
**Почему плохо:** провайдер каталога должен заполнить цену, валюту, НДС и скидочные поля; ручное значение искажает расчет.
**Как надо:** использовать `CUSTOM_PRICE = 'Y'` только в сценариях с собственной логикой расчета.

### ❌ Сохранение корзины заказа через `Basket::save()`
**Почему плохо:** не пересчитываются отгрузки, оплаты, скидки и сумма заказа.
**Как надо:** пересчитать заказ и вызвать `Order::save()`.

## Чек-лист

- [ ] Количество больше нуля до сохранения?
- [ ] После изменения количества выполнен `refresh()` одной позиции?
- [ ] `CUSTOM_PRICE = 'Y'` используется только при собственной логике?
- [ ] Для позиции заказа `PRICE` помечен через `markFieldCustom()`?
- [ ] Корзина заказа сохраняется через `Order::save()`?

## Связанные разделы

- @docs/modules/sale/basket/delete-and-search.md — удаление и поиск позиций.
- @docs/modules/sale/orders/update/change-basket.md — изменение корзины заказа.
- @docs/modules/sale/basket/totals-and-discounts.md — итоги и скидки.
