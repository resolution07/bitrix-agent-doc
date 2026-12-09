---
title: "Купоны: режимы, создание и статусы"
description: "Режимы DiscountCouponsManager, создание купона для правила, добавление в расчет, чтение статусов и очистка набора купонов."
ai_summary: "Режимы MODE_CLIENT, MODE_MANAGER, MODE_ORDER и MODE_EXTERNAL задают контекст купонов. Купон создают через DiscountCouponTable::add() при USE_COUPONS = Y. Статусы: ENTERED, APPLYED, NOT_APPLYED, NOT_FOUND, FREEZE."
tags: [bitrix, sale, discounts, coupons, discountcouponsmanager]
---

# Купоны: режимы, создание и статусы

## Описание

Класс `DiscountCouponsManager` хранит купоны в контексте текущего пользователя, менеджера или заказа. Перед расчетом выберите режим работы: `MODE_CLIENT` — покупатель вводит купон в публичной корзине, `MODE_MANAGER` — менеджер создает заказ, `MODE_ORDER` — пересчет существующего заказа, `MODE_EXTERNAL` — внешний сценарий вне корзины и заказа.

Для правила, которое должно работать по купону, установите `USE_COUPONS = Y` и создайте купон методом `DiscountCouponTable::add()`. Купон не применится до расчета через `Discount::calculate()` или `Order::doFinalAction(true)`.

Метод `add()` добавляет код в менеджер и возвращает `true`, если купон найден и не заблокирован для расчета. Он не применяет скидку: купон начнет влиять на цену только после расчета корзины или заказа.

## Границы

- Покрывает: режимы `MODE_CLIENT`, `MODE_MANAGER`, `MODE_ORDER`, `MODE_EXTERNAL`, `DiscountCouponTable::add()`, `add()`, `get()`, статусы купонов.
- Не покрывает: расчет скидок и структуру правил с `USE_COUPONS`.
- Смежное — `@docs/modules/sale/discounts/calculation.md`: расчет корзины и заказа с купоном; `@docs/modules/sale/discounts/rule-create.md`: правило с `USE_COUPONS = Y`.

## Как выбрать

- Если купон вводит покупатель в корзине — `MODE_CLIENT`.
- Если заказ создает менеджер — `MODE_MANAGER`.
- Если пересчитывается существующий заказ — `MODE_ORDER`.
- Если сценарий вне корзины и заказа — `MODE_EXTERNAL`.

## Параметры

- `DiscountCouponsManager::init($mode, ['userId' => $userId])` — инициализация режима.
- `reInit($mode, $params, true)` — начать с пустого набора купонов.
- `DiscountCouponTable::add([...])` — создать купон: `DISCOUNT_ID`, `COUPON`, `TYPE`, `MAX_USE`, `USER_ID`.
- `DiscountCouponsManager::add($couponCode)` — добавить купон в расчет.
- `get($extMode, $filter, $show, $final)` — прочитать купоны после расчета.
- `delete($couponCode)` и `clear(true)` — удалить один купон или очистить набор.
- `getErrors()` — причины неудачи добавления.

Типы купона: `TYPE_BASKET_ROW` — расходуется при применении к позиции корзины, `TYPE_ONE_ORDER` — одноразовый на заказ, `TYPE_MULTI_ORDER` — многоразовый с лимитом `MAX_USE`.

Статусы: `STATUS_ENTERED` — добавлен, применение не подтверждено; `STATUS_APPLYED` — применился; `STATUS_NOT_APPLYED` — не подошел под условия; `STATUS_NOT_FOUND` — не найден; `STATUS_FREEZE` — заблокирован в текущем контексте.

## Пример

```php
$couponResult = \Bitrix\Sale\Internals\DiscountCouponTable::add([
    'DISCOUNT_ID' => $discountId,
    'COUPON' => 'SALE-10-ORDER',
    'TYPE' => \Bitrix\Sale\Internals\DiscountCouponTable::TYPE_ONE_ORDER,
    'MAX_USE' => 0,
    'USER_ID' => 0,
]);

if (!$couponResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $couponResult->getErrorMessages()));
}

if (!\Bitrix\Sale\DiscountCouponsManager::add('SALE-10-PRODUCT'))
{
    $errors = \Bitrix\Sale\DiscountCouponsManager::getErrors();
    $message = $errors ? implode('; ', $errors) : 'Не удалось добавить купон в расчет';

    throw new \RuntimeException($message);
}
```

Чтение состояния после расчета:

```php
$coupons = \Bitrix\Sale\DiscountCouponsManager::get(
    true,
    [],
    true,
    true
);

foreach ($coupons as $coupon)
{
    echo $coupon['COUPON'] . ': ' . $coupon['STATUS'] . "\n";
}
```

Параметры `get()`: `$extMode = true` возвращает расширенные данные с пояснением причины, `$filter` ограничивает список (например, `['STATUS' => STATUS_APPLYED]`), `$show = true` отдает данные для показа пользователю, `$final = true` переводит неприменившиеся купоны в `STATUS_NOT_APPLYED`.

После удаления или очистки купонов пересчитайте корзину или заказ, иначе старые суммы останутся в рассчитанном объекте.

## Антипаттерны

### ❌ Автоматическая очистка купонов в публичной корзине
**Почему плохо:** покупатель теряет введенный код, а скидка исчезает из расчета без его действия.
**Как надо:** очищать набор через `clear(true)` только в фоновом сценарии, тесте или служебной проверке.

### ❌ Ожидание применения скидки сразу после `add()`
**Почему плохо:** метод только добавляет купон в менеджер, цены меняет расчет.
**Как надо:** вызывать `Discount::calculate()` или `Order::doFinalAction(true)` и затем читать статусы.

### ❌ Хранение названий вариантов вместо кодов при проверке купонов
**Почему плохо:** названия зависят от языка и настроек, сопоставление по ним ненадежно.
**Как надо:** использовать код `COUPON` и статусы менеджера.

## Чек-лист

- [ ] Режим `DiscountCouponsManager` соответствует сценарию: клиент, менеджер, заказ или внешний?
- [ ] У правила установлен `USE_COUPONS = Y`?
- [ ] После `add()` выполняется расчет, а статусы читаются через `get()`?
- [ ] Очистка набора `clear(true)` не выполняется в публичной корзине?
- [ ] Купоны сопоставляются по коду `COUPON`, а не по названию?

## Связанные разделы

- @docs/modules/sale/discounts/calculation.md — расчет корзины и заказа с купоном.
- @docs/modules/sale/discounts/result-and-troubleshooting.md — диагностика статусов.
- @docs/modules/sale/discounts/rule-create.md — правило с `USE_COUPONS = Y`.
