---
title: "Ограничения платежных систем"
description: "Встроенные ограничения sale, строгость проверки, различие клиентского и менеджерского режимов и признак RESTRICTED."
ai_summary: "Ограничение проверяет доступность системы для оплаты и заказа. Встроенный менеджер регистрирует PersonType, Price, PercentPrice, Currency, Delivery, Site, TradeBinding, ProductCategory и ConcreteProduct. Строгость зависит от режима."
tags: [bitrix, sale, payments, restrictions, paysystem, mode]
---

# Ограничения платежных систем

## Описание

Ограничение платежной системы проверяет, доступен ли способ оплаты для конкретной оплаты и связанного заказа.

Встроенный менеджер ограничений — `Bitrix\Sale\Services\PaySystem\Restrictions\Manager`. Он регистрирует ограничения:

- `PersonType` — по типу плательщика;
- `Price` — по сумме оплаты;
- `PercentPrice` — по проценту суммы заказа;
- `Currency` — по валюте;
- `Delivery` — по службе доставки;
- `Site` — по сайту;
- `TradeBinding` — по привязке к торговой платформе;
- `ProductCategory` — по категории товара;
- `ConcreteProduct` — по конкретному товару.

При выборе системы `PaySystem\Manager::getListWithRestrictions()` вызывает `Restrictions\Manager::checkService()` для каждой активной системы.

## Границы

- Покрывает: `Services\PaySystem\Restrictions\Manager`, встроенные ограничения, `getSeverity()`, режимы проверки и признак `RESTRICTED`.
- Не покрывает: собственные ограничения и подбор компании или кассы для оплаты.
- Смежное — `@docs/modules/sale/payments/custom-restriction.md` и `@docs/modules/sale/payments/create.md`.

## Как выбрать

- Показ систем покупателю — `MODE_CLIENT`, в результате только прошедшие проверку.
- Административный выбор — `MODE_MANAGER`, мягкие ограничения дают `RESTRICTED`.

## Параметры

Строгость ограничения определяет метод `getSeverity($mode)` его класса:

- базовый класс `Restriction` возвращает строгое ограничение в клиентском режиме и мягкое в режиме менеджера;
- `PersonType` и `Site` возвращают строгое ограничение в обоих режимах;
- `Price` и `PercentPrice` возвращают мягкое ограничение в обоих режимах.

Если для оплаты нет заранее сохраненных привязок доступных систем, в клиентском режиме система попадает в результат, только если все ограничения пройдены. В режиме менеджера система с нарушенным мягким ограничением может попасть в список с признаком `RESTRICTED`, а с нарушенным строгим — исключается.

## Пример

```php
$paySystemList = \Bitrix\Sale\PaySystem\Manager::getListWithRestrictions(
    $payment,
    \Bitrix\Sale\Services\Base\RestrictionManager::MODE_MANAGER
);

foreach ($paySystemList as $paySystem)
{
    if (isset($paySystem['RESTRICTED']))
    {
        continue;
    }

    echo $paySystem['NAME'];
}
```

Для клиентского сценария используйте `MODE_CLIENT`: результат содержит только доступные системы.

## Антипаттерны

### ❌ Проверка ограничений вручную по отдельным полям заказа
**Почему плохо:** не учитываются все зарегистрированные ограничения, их строгость и режим проверки.
**Как надо:** использовать `getListWithRestrictions()` или `checkService()`.

### ❌ Показ систем с признаком `RESTRICTED` покупателю
**Почему плохо:** мягкое ограничение означает, что система не подходит для текущей оплаты, и покупатель получит ошибку.
**Как надо:** в клиентском режиме показывать только прошедшие проверку системы.

## Чек-лист

- [ ] Ограничения проверяются через `getListWithRestrictions()` или `checkService()`?
- [ ] Режим `MODE_CLIENT` или `MODE_MANAGER` соответствует сценарию?
- [ ] Системы с `RESTRICTED` не показываются покупателю?
- [ ] Учтена строгость ограничений для выбранного режима?

## Связанные разделы

- @docs/modules/sale/payments/custom-restriction.md — собственное ограничение.
- @docs/modules/sale/payments/create.md — выбор системы.
- @docs/modules/sale/settings/delivery-and-payment.md — проверка перед заказом.
