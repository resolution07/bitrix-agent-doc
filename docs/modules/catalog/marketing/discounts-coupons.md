---
title: "Скидки и купоны в каталоге"
description: "Создание скидки через CCatalogDiscount::Add с деревом CONDITIONS, купон DiscountCouponTable::add, setUseCoupons и менеджер купонов sale."
ai_summary: "Скидку создают CCatalogDiscount::Add с VALUE_TYPE, VALUE и деревом CONDITIONS; купон — DiscountCouponTable::add с DISCOUNT_ID и кодом, затем включают setUseCoupons. Купон передают в расчет через Sale\\DiscountCouponsManager::add, активные скидки читают GetDiscountByProduct."
tags: [bitrix, catalog, discounts, coupons, sale]
---

# Скидки и купоны в каталоге

## Описание

Скидка задает правило изменения цены, а купон ограничивает применение скидки
кодом. Порядок работы: создать скидку, создать купон, включить использование
купонов, добавить код купона в расчет, проверить активные скидки товара.

**Скидка.** `CCatalogDiscount::Add()` принимает `SITE_ID`, `ACTIVE`, `NAME`,
`SORT`, `VALUE_TYPE` (`TYPE_PERCENT` — скидка в процентах), `VALUE`, `CURRENCY`
(поле нужно и для процентной скидки) и `CONDITIONS` — дерево условий. В дереве
`CondGroup` объединяет условия, `DATA.All = AND` требует выполнения всех
дочерних условий, `DATA.True = True` означает проверку условий, а не отрицание;
`CondIBElement` выбирает товар по `ID`, `logic = Equal` требует точного
совпадения. Метод возвращает идентификатор скидки или `false`.

При создании через `CCatalogDiscount::Add()` поле `USE_COUPONS` в параметры
не включают: купон создают отдельным шагом и включают купоны через
`\Bitrix\Catalog\DiscountTable::setUseCoupons()`.

**Купон.** `\Bitrix\Catalog\DiscountCouponTable::add()` принимает
`DISCOUNT_ID`, `ACTIVE`, `COUPON` (строка до 32 символов) и `TYPE`
(например, `TYPE_ONE_ORDER`). Код должен быть уникальным.

**Расчет.** Купон добавляют в менеджер модуля `sale`:
`\Bitrix\Sale\DiscountCouponsManager::add('CODE')`. Активные скидки товара
возвращает `CCatalogDiscount::GetDiscountByProduct()` с учетом групп
пользователя, типов цен и сайта.

## Границы

- Покрывает: скидку `CCatalogDiscount::Add()` с деревом `CONDITIONS`, купон `DiscountCouponTable::add()`, `setUseCoupons()`, `DiscountCouponsManager::add()`, `GetDiscountByProduct()`.
- Не покрывает: комплекты и итоговый расчет цены со скидками.
- Комплекты — `@docs/modules/catalog/marketing/sets.md`; итоговая цена — `@docs/modules/catalog/prices/optimal-price.md`.

## Как выбрать

- Скидка действует без кода — создают только скидку.
- Скидка открывается кодом — создают купон и включают его через `setUseCoupons()`.

## Параметры

- `CCatalogDiscount::Add()`: `SITE_ID`, `VALUE_TYPE`, `VALUE`, `CURRENCY`,
  `CONDITIONS`.
- `DiscountCouponTable::add()`: `DISCOUNT_ID`, `ACTIVE`, `COUPON`, `TYPE`.
- `DiscountTable::setUseCoupons($discountId, 'Y')` — включение купонов.
- `DiscountCouponsManager::add()` — передача купона в расчет.
- `GetDiscountByProduct()` — активные скидки товара.

## Пример

```php
$couponResult = \Bitrix\Catalog\DiscountCouponTable::add([
    'DISCOUNT_ID' => $discountId,
    'ACTIVE'      => 'Y',
    'COUPON'      => 'SALE-10-PRODUCT',
    'TYPE'        => \Bitrix\Catalog\DiscountCouponTable::TYPE_ONE_ORDER,
]);

if (!$couponResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $couponResult->getErrorMessages()));
}

\Bitrix\Catalog\DiscountTable::setUseCoupons($discountId, 'Y');
```

```php
if (!\Bitrix\Sale\DiscountCouponsManager::add('SALE-10-PRODUCT'))
{
    throw new \RuntimeException('Не удалось добавить купон в расчет');
}
```

## Антипаттерны

### ❌ `USE_COUPONS` в параметрах `CCatalogDiscount::Add()`
**Почему плохо:** параметр не применяется, скидка останется без привязки
к купону.
**Как надо:** создавать купон отдельно и вызывать `setUseCoupons()`.

### ❌ `CCatalogDiscount::SetCoupon()` в новом коде
**Почему плохо:** методы `SetCoupon`, `GetCoupons`, `ClearCoupon` устарели,
купон не попадет в расчет заказа модуля `sale`.
**Как надо:** `\Bitrix\Sale\DiscountCouponsManager::add()`.

### ❌ `CCatalogDiscount::GetDiscountProductsList()`
**Почему плохо:** метод устарел и не учитывает актуальные условия скидок.
**Как надо:** использовать `GetDiscountByProduct()` и расчет итоговой цены.

## Исключения и legacy

- `CCatalogDiscount::SetCoupon()`, `GetCoupons()` и `ClearCoupon()` устарели; замена — `\Bitrix\Sale\DiscountCouponsManager`.
- `CCatalogDiscount::GetDiscountProductsList()` устарел; активные скидки читают через `GetDiscountByProduct()`.

## Чек-лист

- [ ] `USE_COUPONS` не передается в `CCatalogDiscount::Add()`?
- [ ] Купон создан через `DiscountCouponTable::add()` с уникальным кодом?
- [ ] Купон передан в расчет через `DiscountCouponsManager::add()`?
- [ ] Для процентной скидки задана `CURRENCY`?
- [ ] `SetCoupon()` и `GetDiscountProductsList()` не используются в новом коде?

## Связанные разделы

- @docs/modules/catalog/marketing/sets.md — комплекты и наборы.
- @docs/modules/catalog/prices/optimal-price.md — расчет со скидками.
- @docs/modules/catalog/deprecated-methods.md — устаревшие методы.
