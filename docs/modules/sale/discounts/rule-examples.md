---
title: "Примеры правил: товар, раздел, доставка"
description: "Готовые конфигурации правил для скидки на товар и раздел, скидки на доставку, а также обновление и удаление правила."
ai_summary: "Скидку на товар и раздел задают через CondBsktProductGroup с CondIBElement и CondIBSection, а в действии дублируют ограничение через ActSaleSubGrp. Скидку на доставку задают ActSaleDelivery. Удаляют правило через DiscountTable::delete()."
tags: [bitrix, sale, discounts, examples, delivery, csalediscount]
---

# Примеры правил: товар, раздел, доставка

## Описание

Для скидки на конкретные товары или разделы используйте условие `CondBsktProductGroup`. Внутри него можно указать товары через `CondIBElement`, а разделы через `CondIBSection`. Такое же ограничение нужно добавить в действие, чтобы скидка изменила только подходящие позиции корзины.

Скидка на доставку использует действие `ActSaleDelivery`. В условиях правила укажите минимальную сумму заказа и выбранную службу доставки.

Для изменения существующего правила используйте `CSaleDiscount::Update()`, для удаления — `Bitrix\Sale\Internals\DiscountTable::delete()`; метод `CSaleDiscount::Delete()` устарел.

## Границы

- Покрывает: готовые правила на товар и раздел, скидку на доставку, обновление через `Update()` и удаление через `DiscountTable::delete()`.
- Не покрывает: общее описание деревьев и порядок применения правил.
- Смежное — `@docs/modules/sale/discounts/rule-create.md`: структура деревьев и `CLASS_ID`; `@docs/modules/sale/discounts/calculation.md`: применение правил к корзине и заказу.

## Параметры

- `CondBsktProductGroup` с `Found => Found` — в корзине должна быть подходящая позиция.
- `CondIBSection` и `CondIBElement` с `logic => Equal` и ключом `value`.
- `ActSaleSubGrp` — ограничение действия, дублирующее условие.
- `ActSaleDelivery` с `Type => Discount` и `Unit => Cur`.
- `CSaleDiscount::Update($id, $fields)` — изменить поля правила.
- `DiscountTable::delete($id)` — удалить правило, возвращает `DeleteResult`.

## Пример

Скидка 15% на товар и раздел:

```php
$discountId = \CSaleDiscount::Add([
    'LID' => $siteId,
    'NAME' => 'Скидка 15% на товар и раздел',
    'ACTIVE' => 'Y',
    'SORT' => 100,
    'PRIORITY' => 1,
    'LAST_DISCOUNT' => 'N',
    'LAST_LEVEL_DISCOUNT' => 'N',
    'CURRENCY' => \Bitrix\Sale\Internals\SiteCurrencyTable::getSiteCurrency($siteId),
    'USER_GROUPS' => $userGroupIds,
    'USE_COUPONS' => 'N',
    'CONDITIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => ['All' => 'AND', 'True' => 'True'],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'CondBsktProductGroup',
                'DATA' => ['Found' => 'Found', 'All' => 'OR'],
                'CHILDREN' => [
                    [
                        'CLASS_ID' => 'CondIBSection',
                        'DATA' => ['logic' => 'Equal', 'value' => $sectionId],
                    ],
                    [
                        'CLASS_ID' => 'CondIBElement',
                        'DATA' => ['logic' => 'Equal', 'value' => [$productId]],
                    ],
                ],
            ],
        ],
    ],
    'ACTIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => ['All' => 'AND'],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'ActSaleBsktGrp',
                'DATA' => [
                    'Type' => 'Discount',
                    'Value' => 15,
                    'Unit' => 'Perc',
                    'Max' => 0,
                    'All' => 'OR',
                    'True' => 'True',
                ],
                // Без ограничения действия скидка может примениться шире условия
                'CHILDREN' => [
                    [
                        'CLASS_ID' => 'ActSaleSubGrp',
                        'DATA' => ['All' => 'OR', 'True' => 'True'],
                        'CHILDREN' => [
                            [
                                'CLASS_ID' => 'CondIBSection',
                                'DATA' => ['logic' => 'Equal', 'value' => $sectionId],
                            ],
                        ],
                    ],
                    [
                        'CLASS_ID' => 'ActSaleSubGrp',
                        'DATA' => ['All' => 'AND', 'True' => 'True'],
                        'CHILDREN' => [
                            [
                                'CLASS_ID' => 'CondIBElement',
                                'DATA' => ['logic' => 'Equal', 'value' => [$productId]],
                            ],
                        ],
                    ],
                ],
            ],
        ],
    ],
]);
```

Скидка `200` на доставку при сумме заказа от `5000`:

```php
$discountId = \CSaleDiscount::Add([
    'LID' => $siteId,
    'NAME' => 'Скидка 200 на доставку от 5000',
    'ACTIVE' => 'Y',
    'SORT' => 100,
    'PRIORITY' => 1,
    'LAST_DISCOUNT' => 'N',
    'LAST_LEVEL_DISCOUNT' => 'N',
    'CURRENCY' => \Bitrix\Sale\Internals\SiteCurrencyTable::getSiteCurrency($siteId),
    'USER_GROUPS' => $userGroupIds,
    'USE_COUPONS' => 'N',
    'CONDITIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => ['All' => 'AND', 'True' => 'True'],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'CondBsktAmtGroup',
                'DATA' => ['logic' => 'EqGr', 'Value' => 5000, 'All' => 'AND'],
                'CHILDREN' => [],
            ],
            [
                'CLASS_ID' => 'CondSaleDelivery',
                'DATA' => ['logic' => 'Equal', 'value' => [$deliveryId]],
            ],
        ],
    ],
    'ACTIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => ['All' => 'AND'],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'ActSaleDelivery',
                'DATA' => ['Type' => 'Discount', 'Value' => 200, 'Unit' => 'Cur'],
            ],
        ],
    ],
]);
```

Обновление и удаление:

```php
$updatedDiscountId = \CSaleDiscount::Update(
    $discountId,
    [
        'ACTIVE' => 'N',
        'SORT' => 200,
    ]
);

if ((int)$updatedDiscountId <= 0)
{
    global $APPLICATION;

    $exception = $APPLICATION->GetException();
    throw new \RuntimeException(
        $exception ? $exception->GetString() : 'Не удалось обновить правило'
    );
}

$deleteResult = \Bitrix\Sale\Internals\DiscountTable::delete($discountId);

if (!$deleteResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deleteResult->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Ограничение только в условии без `ActSaleSubGrp`
**Почему плохо:** действие применится ко всем позициям, а не только к выбранному товару или разделу.
**Как надо:** дублировать ограничение в `ActSaleBsktGrp` через `ActSaleSubGrp`.

### ❌ `CSaleDiscount::Delete()` в новом коде
**Почему плохо:** метод устарел, ошибки удаления не возвращаются объектом результата.
**Как надо:** `Bitrix\Sale\Internals\DiscountTable::delete()` с проверкой `isSuccess()`.

### ❌ Проверка успеха создания только по непустому массиву
**Почему плохо:** `CSaleDiscount::Add()` возвращает идентификатор или `0`, а причину нужно читать из исключения приложения.
**Как надо:** проверять `(int)$discountId <= 0` и выводить `$APPLICATION->GetException()`.

## Исключения и legacy

- `CSaleDiscount::Delete()` устарел: удаляйте правило через `Bitrix\Sale\Internals\DiscountTable::delete()` с проверкой `isSuccess()`.

## Чек-лист

- [ ] Ограничение условия продублировано в `ActSaleBsktGrp` через `ActSaleSubGrp`?
- [ ] Скидка на доставку использует `ActSaleDelivery` с `Type` и `Unit`?
- [ ] Обновление выполняется через `CSaleDiscount::Update()`, удаление — через `DiscountTable::delete()`?
- [ ] Результат удаления проверяется через `isSuccess()`?

## Связанные разделы

- @docs/modules/sale/discounts/rule-create.md — структура деревьев и `CLASS_ID`.
- @docs/modules/sale/discounts/calculation.md — применение правил к корзине и заказу.
- @docs/modules/sale/discounts/coupons.md — правила с купонами.
