---
title: "Результат расчета скидок и диагностика"
description: "Структура результата применения правил, чтение сохраненных скидок заказа, частые причины неприменения и связь с торговым каталогом."
ai_summary: "getApplyResult(false) содержит DISCOUNT_LIST, COUPON_LIST, APPLY_BLOCKS и FULL_DISCOUNT_LIST; APPLY = Y значит правило повлияло на расчет. Сохраненный результат читают через OrderDiscount::loadResultFromDb(). Неприменение проверяют в том же контексте, где оформляется заказ."
tags: [bitrix, sale, discounts, result, troubleshooting, catalog]
---

# Результат расчета скидок и диагностика

## Описание

Пока заказ находится в памяти, результат расчета доступен через объект скидок заказа. Метод `getApplyResult(false)` содержит блоки `DISCOUNT_LIST` (правила расчета), `COUPON_LIST` (купоны), `APPLY_BLOCKS` (применение к товарам, доставке и заказу) и `FULL_DISCOUNT_LIST` (расширенное описание правил).

В `DISCOUNT_LIST` и `COUPON_LIST` есть поле `APPLY`: `Y` — правило или купон повлияли на расчет, `N` — участвовали в проверке, но не изменили итог. Внутри `APPLY_BLOCKS` результат группируется по `BASKET`, `ORDER` и `BASKET_ROUND`.

Метод `getApplyResult(true)` возвращает расширенный результат для отображения и убирает `APPLY_BLOCKS`: примененные скидки по позициям находятся в `RESULT['BASKET']`.

Если правило или купон не применились, проверяйте расчет в том же контексте, в котором покупатель оформляет заказ. Изменение пользователя, сайта, корзины, доставки или типа цены может изменить результат.

## Границы

- Покрывает: структуру `getApplyResult()`, `DISCOUNT_LIST`, `COUPON_LIST`, `APPLY_BLOCKS`, `loadResultFromDb()`, причины неприменения.
- Не покрывает: создание правил и режимы купонов.
- Смежное — `@docs/modules/sale/discounts/calculation.md`: запуск расчета; `@docs/modules/sale/discounts/coupons.md`: статусы купонов.

## Как выбрать

- Если нужен полный результат с блоками — `getApplyResult(false)`.
- Если нужен расширенный результат для показа — `getApplyResult(true)`.
- Если нужны цены позиций для компонентов — `getShowPrices()`.

## Параметры

- `$discount->getApplyResult(false)` — полный результат с блоками.
- `$discount->getApplyResult(true)` — расширенный результат для показа.
- `$discount->getShowPrices()` — цены позиций для публичных компонентов.
- `OrderDiscount::loadResultFromDb($orderId)` — сохраненный результат, возвращает `Result`.
- `OrderRulesTable::getList()` — низкоуровневое чтение примененных правил: `ENTITY_TYPE`, `ENTITY_ID`, `COUPON_ID`, `APPLY`.

Частые причины: купон не найден, неактивен или вне периода; правило неактивно; купон привязан к другому пользователю или исчерпал лимит; условия не совпали с товарами, суммой, доставкой или сайтом; правило требует купон, а его нет; предыдущее правило остановило расчет; позиция имеет пользовательскую цену или закрыта для скидок; правило доставки проверено до выбора службы; корзина рассчитана без актуальных цен; заказ изменен после расчета без `doFinalAction(true)`.

## Пример

```php
$discount = $order->getDiscount();
$applyResult = $discount->getApplyResult(false);

$extendedApplyResult = $discount->getApplyResult(true);
$showPrices = $discount->getShowPrices();
```

Сохраненный результат:

```php
$result = \Bitrix\Sale\OrderDiscount::loadResultFromDb($orderId);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$discountData = $result->getData();
```

Проверка работы купона:

```php
$coupons = \Bitrix\Sale\DiscountCouponsManager::get(
    true,
    [],
    true,
    true
);

foreach ($coupons as $coupon)
{
    if ($coupon['STATUS'] === \Bitrix\Sale\DiscountCouponsManager::STATUS_APPLYED)
    {
        continue;
    }

    $reason = '';
    if (!empty($coupon['CHECK_CODE_TEXT']) && is_array($coupon['CHECK_CODE_TEXT']))
    {
        $reason = implode('; ', $coupon['CHECK_CODE_TEXT']);
    }

    echo $coupon['COUPON'] . ': ' . ($reason ?: 'Купон не применился') . "\n";
}
```

Для вывода цены позиции используйте данные объекта корзины или `getShowPrices()`. Не пересчитывайте скидку повторно по проценту из названия правила.

Исходные товарные данные приходят из модуля `catalog`: товары, торговые предложения, цены, типы цен, валюты и остатки. Проверьте, что товар добавлен в корзину с правильными `PRODUCT_ID`, `MODULE`, ценой и валютой, цена доступна текущему пользователю и сайту, количество соответствует условиям, а корзина пересчитана через `refresh()`.

## Антипаттерны

### ❌ Пересчет скидки по проценту из названия правила
**Почему плохо:** название не является контрактом, а расчет учитывает порядок правил, ограничения и округление.
**Как надо:** читать результат через `getApplyResult()` или `getShowPrices()`.

### ❌ Диагностика в контексте другого пользователя или сайта
**Почему плохо:** правила зависят от групп пользователя, сайта, доставки и типа цены — результат будет другим.
**Как надо:** воспроизводить расчет в том же контексте, что и оформление заказа.

### ❌ Дублирование округления в коде правила
**Почему плохо:** цена уже округлена по правилам каталога, повторное округление искажает итог.
**Как надо:** использовать API каталога и не округлять повторно.

## Чек-лист

- [ ] Результат читается через `getApplyResult()`, а не пересчитывается по проценту из названия?
- [ ] Поле `APPLY = Y` проверяется для правил и купонов?
- [ ] Сохраненный результат читается через `OrderDiscount::loadResultFromDb()`?
- [ ] Диагностика выполняется в контексте пользователя и сайта оформления?
- [ ] Причины отказа читаются из `CHECK_CODE_TEXT`?

## Связанные разделы

- @docs/modules/sale/discounts/calculation.md — запуск расчета.
- @docs/modules/sale/discounts/coupons.md — статусы купонов.
- @docs/modules/sale/discounts/rule-structure.md — порядок и флаги остановки.
