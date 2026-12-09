---
title: "Компания продавца в заказе"
description: "Создание компании через CompanyTable и выбор доступной компании для оплаты или отгрузки по правилам ограничений."
ai_summary: "Компания описывает юридическое лицо продавца и участвует в правилах оплат, доставок и касс. Создают через CompanyTable::add(), а доступную компанию получают через Services\\Company\\Manager::getAvailableCompanyIdByEntity()."
tags: [bitrix, sale, settings, company, restrictions, payments]
---

# Компания продавца в заказе

## Описание

Компания в модуле `sale` описывает юридическое лицо продавца. Компания может участвовать в правилах доступности оплат, доставок и касс.

Создайте компанию через `\Bitrix\Sale\Internals\CompanyTable::add()`. Минимально нужно передать название. Если используете код компании, заранее проверьте, нет ли такой записи.

## Границы

- Покрывает: `CompanyTable::add()`, поля `NAME`, `CODE`, `ACTIVE`, `ADDRESS` и `Services\Company\Manager::getAvailableCompanyIdByEntity()`.
- Не покрывает: подбор кассы и правила доступности платежных систем.
- Смежное — `@docs/modules/sale/payments/company-and-cashbox.md`, `@docs/modules/sale/settings/overview.md`.

## Как выбрать

- Компания уже существует — найти ее по `CODE` через `CompanyTable::getList()`.
- Компании нет — создать через `CompanyTable::add()` с заполненным `CODE`.

## Параметры

- `NAME` — название юридического лица продавца.
- `CODE` — символьный код компании; используйте его, чтобы не создать дубль.
- `ADDRESS` — адрес компании для документов и связанных сценариев.
- `ACTIVE` — активность компании, значение `Y`.
- `SORT` — порядок в списках.

Чтобы использовать компанию в оплате или отгрузке, проверьте доступность через `\Bitrix\Sale\Services\Company\Manager`. Метод `getAvailableCompanyIdByEntity()` возвращает первую активную компанию, которая проходит правила для переданного объекта.

## Пример

```php
$companyCode = 'romashka';
$company = \Bitrix\Sale\Internals\CompanyTable::getList([
    'select' => ['ID'],
    'filter' => ['=CODE' => $companyCode],
    'limit' => 1,
])->fetch();

if ($company)
{
    $companyId = (int)$company['ID'];
}
else
{
    $result = \Bitrix\Sale\Internals\CompanyTable::add([
        'NAME' => 'ООО Ромашка',
        'CODE' => $companyCode,
        'ACTIVE' => 'Y',
        'SORT' => 100,
        'ADDRESS' => 'Москва, ул. Примерная, д. 1',
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }

    $companyId = (int)$result->getId();
}
```

Выбор доступной компании для оплаты:

```php
$availableCompanyId = \Bitrix\Sale\Services\Company\Manager::getAvailableCompanyIdByEntity(
    $payment,
    \Bitrix\Sale\Services\Company\Restrictions\Manager::MODE_CLIENT
);

if ($availableCompanyId > 0)
{
    $payment->setField('COMPANY_ID', $availableCompanyId);
}
```

Положительное число в результате — идентификатор доступной компании. Код записывает его в поле `COMPANY_ID` объекта оплаты.

## Антипаттерны

### ❌ Запись `COMPANY_ID` без проверки правил компании
**Почему плохо:** выбранная компания может не проходить ограничения для оплаты, отгрузки или кассы.
**Как надо:** получать идентификатор через `getAvailableCompanyIdByEntity()`.

### ❌ Создание компании по названию без кода
**Почему плохо:** при повторном запуске скрипта появляется дубль юридического лица.
**Как надо:** задать `CODE` и искать компанию по нему.

## Чек-лист

- [ ] Компания ищется по `CODE` перед созданием?
- [ ] `COMPANY_ID` записывается через `getAvailableCompanyIdByEntity()`?
- [ ] Указан ли `ACTIVE = 'Y'`?
- [ ] Проверяется ли `isSuccess()` результата `add()`?

## Связанные разделы

- @docs/modules/sale/payments/company-and-cashbox.md — компания в оплате и подбор кассы.
- @docs/modules/sale/settings/overview.md — последовательность настройки магазина.
- @docs/modules/sale/reference/settings-fields.md — таблицы настроек.
