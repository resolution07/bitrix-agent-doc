---
title: "Связь оплаты с компанией и кассой"
description: "Поле COMPANY_ID, выбор компании по правилам, проверка доступных касс и разделение ответственности оплаты и фискализации."
ai_summary: "COMPANY_ID связывает оплату с юридическим лицом продавца и влияет на бизнес-значения и выбор кассы. Компанию подбирают getAvailableCompanyIdByEntity(), кассы — Cashbox\\Manager::getListWithRestrictions(). Оплата не печатает чек сама."
tags: [bitrix, sale, payments, company, cashbox, restrictions]
---

# Связь оплаты с компанией и кассой

## Описание

Компания влияет на бизнес-значения и выбор кассы, а платежная система может участвовать в ограничениях кассы и подготовке чека.

Поле `COMPANY_ID` связывает оплату с компанией продавца. Компания может влиять на бизнес-значения платежной системы, например реквизиты продавца, на доступность компании для оплаты через `Services\Company\Manager` и на доступность кассы, если касса ограничена по компании.

Оплата не печатает чек сама: за это отвечает подсистема касс. При этом оплата влияет на выбор кассы и данные чека:

- чек может быть связан с оплатой через `PAYMENT_ID`;
- касса может быть ограничена по платежной системе;
- касса может быть ограничена по компании;
- тип оплаты в чеке зависит от сценария оплаты и класса чека.

## Границы

- Покрывает: `COMPANY_ID` оплаты, выбор компании `Services\Company\Manager::getAvailableCompanyIdByEntity()`, доступные кассы `Cashbox\Manager::getListWithRestrictions()`, влияние компании на чек.
- Не покрывает: устройство ограничений платежных систем, настройку касс и фискализацию чеков.
- Смежное — `@docs/modules/sale/payments/restrictions.md` и `@docs/modules/sale/cashbox/overview.md`.

## Как выбрать

- Нужно запретить платежную систему для компании — правило компании по платежной системе.
- Условие проекта не описывается правилом компании — собственное ограничение с проверкой `COMPANY_ID`.

## Параметры

- `Payment::setField('COMPANY_ID', $companyId)` — записать компанию в оплату.
- `Services\Company\Manager::getAvailableCompanyIdByEntity($payment, $mode)` — первая доступная компания.
- `Services\Company\Manager::getListWithRestrictions($payment, $mode)` — список компаний.
- `Cashbox\Manager::getListWithRestrictions($payment)` — доступные кассы.
- `MODE_CLIENT` — клиентский режим проверки ограничений.

Правила компаний находятся отдельно от ограничений платежных систем. Если нужно запретить систему для компании, настройте правило компании по платежной системе или создайте пользовательское ограничение, которое проверяет `COMPANY_ID`.

## Пример

```php
$companyId = \Bitrix\Sale\Services\Company\Manager::getAvailableCompanyIdByEntity(
    $payment,
    \Bitrix\Sale\Services\Base\RestrictionManager::MODE_CLIENT
);

if ($companyId > 0)
{
    $result = $payment->setField('COMPANY_ID', $companyId);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Проверка касс:

```php
$cashboxList = \Bitrix\Sale\Cashbox\Manager::getListWithRestrictions($payment);

foreach ($cashboxList as $cashbox)
{
    echo $cashbox['NAME'];
}
```

Встроенные ограничения касс включают ограничение по платежной системе, торговой платформе и компании. Если у оплаты заполнены `PAY_SYSTEM_ID` и `COMPANY_ID`, эти поля участвуют в подборе кассы.

## Антипаттерны

### ❌ Считать платежную систему заменой кассы
**Почему плохо:** настройки системы отвечают за оплату, а настройки кассы — за фискализацию; без кассы чек не сформируется.
**Как надо:** настраивать и систему, и кассу, проверяя ограничения каждой.

### ❌ Запись `COMPANY_ID` без проверки правил
**Почему плохо:** компания может не проходить ограничения для оплаты и кассы.
**Как надо:** получать идентификатор через `getAvailableCompanyIdByEntity()`.

## Чек-лист

- [ ] Компания записана через `getAvailableCompanyIdByEntity()`, а не вручную?
- [ ] `COMPANY_ID` заполняется до подбора кассы?
- [ ] Для чека проверены ограничения кассы по компании и платежной системе?
- [ ] Код не считает платежную систему заменой кассы?
- [ ] Результат `setField('COMPANY_ID', …)` проверяется через `isSuccess()`?

## Связанные разделы

- @docs/modules/sale/settings/companies.md — создание компании.
- @docs/modules/sale/cashbox/overview.md — кассы и чеки.
- @docs/modules/sale/payments/restrictions.md — ограничения систем.
