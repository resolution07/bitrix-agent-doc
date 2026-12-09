---
title: "Итоги корзины, скидки и пересчет"
description: "Вес и стоимость корзины, предварительный расчет скидок, пересчет позиций через refresh и получение orderable-позиций."
ai_summary: "getWeight(), getBasePrice() и getPrice() дают итоги корзины. Скидки для самостоятельной корзины считают через Discount::buildFromBasket() и applyDiscount(). Перед заказом вызывают refresh() и getOrderableItems()."
tags: [bitrix, sale, basket, totals, discounts, refresh, orderable]
---

# Итоги корзины, скидки и пересчет

## Описание

Вес и стоимость нужны для предварительного вывода корзины, расчета доставки и проверки ограничений перед оформлением заказа. Загрузите корзину и получите значения из объекта `$basket`.

До оформления заказа скидки в корзине остаются предварительными. Перед показом итоговой стоимости пересчитайте корзину и учтите, что сценарий создания заказа выполняет финальный расчет скидок.

Перед созданием заказа пересчитайте корзину: код обновит цену, доступность, остаток, НДС и другие данные, которые могли измениться после добавления товара.

## Границы

- Покрывает: `getWeight()`, `getBasePrice()`, `getPrice()`, `refresh()`, `RefreshFactory`, `getOrderableItems()` и предварительные скидки.
- Не покрывает: расчет скидок заказа и резервирование.
- Скидки заказа — `@docs/modules/sale/architecture/discounts-and-reservation.md`; пересчет — `@docs/modules/sale/orders/update/recalc-save.md`.

## Как выбрать

- Итоги для самостоятельной корзины — `buildFromBasket()` и `applyDiscount()`.
- Позиции для нового заказа — `getOrderableItems()`, а не вся корзина.
- Сохраненный заказ — `doFinalAction(true)`, а не `buildFromBasket()`.

## Параметры

- `getWeight()` — общий вес позиций корзины.
- `getBasePrice()` — стоимость без учета скидок и наценок.
- `getPrice()` — стоимость с учетом примененных скидок и наценок.
- `refresh()` — полный пересчет корзины через провайдера.
- `RefreshFactory::create(TYPE_FULL)` — стратегия полного пересчета.
- `RefreshFactory::createSingle($basketCode)` — пересчет одной строки.
- `getOrderableItems()` — новый объект корзины только с позициями, доступными для покупки.

Метод `RefreshFactory` учитывает настройку `basket_refresh_gap` модуля `sale`: если интервал обновления позиции не наступил, стратегия может не запрашивать данные у провайдера повторно.

## Пример

Итоги корзины:

```php
$weight = $basket->getWeight();
$basePrice = $basket->getBasePrice();
$price = $basket->getPrice();
```

Предварительный расчет скидок:

```php
$context = new \Bitrix\Sale\Discount\Context\Fuser($basket->getFUserId());
$discount = \Bitrix\Sale\Discount::buildFromBasket($basket, $context);
$discountResult = $discount->calculate();

if (!$discountResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $discountResult->getErrorMessages()));
}

$discountData = $discountResult->getData();

if (isset($discountData['BASKET_ITEMS']))
{
    $applyResult = $basket->applyDiscount($discountData['BASKET_ITEMS']);

    if (!$applyResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $applyResult->getErrorMessages()));
    }
}
```

Пересчет и получение позиций для заказа:

```php
$refreshResult = $basket->refresh(
    \Bitrix\Sale\Basket\RefreshFactory::create(
        \Bitrix\Sale\Basket\RefreshFactory::TYPE_FULL
    )
);

if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$orderableBasket = $basket->getOrderableItems();
```

После `applyDiscount()` метод `getPrice()` вернет стоимость с примененными скидками для текущего объекта корзины. Сохраняйте корзину только тогда, когда эти значения нужно записать.

## Антипаттерны

### ❌ Вызов `refreshData()`
**Почему плохо:** метод устарел и передает выполнение в `refresh()`; первый параметр со списком полей он не использует.
**Как надо:** вызывать `refresh()` с явной стратегией `RefreshFactory`.

### ❌ Передача в заказ всей корзины вместо `getOrderableItems()`
**Почему плохо:** в заказ попадут отложенные и недоступные позиции.
**Как надо:** передавать результат `getOrderableItems()` и проверять его на пустоту.

### ❌ Расчет скидок через `buildFromBasket()` для корзины заказа
**Почему плохо:** сохраненный заказ пересчитывается другой веткой расчета, и результат расходится с заказом.
**Как надо:** для заказа вызывать `doFinalAction(true)`.

## Исключения и legacy

- `refreshData()` устарел: он передает выполнение в `refresh()` и не использует список полей. Вызывать `refresh()` с `RefreshFactory`.

## Чек-лист

- [ ] Перед показом итогов корзина пересчитана через `refresh()`?
- [ ] В заказ передается `getOrderableItems()`, а не вся корзина?
- [ ] Скидки заказа считаются через `doFinalAction(true)`?
- [ ] `refreshData()` не вызывается?
- [ ] `RefreshFactory` учитывает настройку `basket_refresh_gap`?

## Связанные разделы

- @docs/modules/sale/orders/create/prepare-basket.md — подготовка корзины к заказу.
- @docs/modules/sale/architecture/discounts-and-reservation.md — расчет скидок и резервов.
- @docs/modules/sale/orders/update/recalc-save.md — пересчет сохраненного заказа.
