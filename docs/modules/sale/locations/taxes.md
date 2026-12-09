---
title: "Налоги заказа и отличие от НДС товара"
description: "Расчет налогов по местоположению, настройка CSaleTax и CSaleTaxRate, пересчет заказа и чтение сохраненных налоговых строк."
ai_summary: "Налоги заказа зависят от местоположения и настроек sale, НДС товара — от настроек catalog и полей VAT_RATE и VAT_INCLUDED корзины. Ставки задают CSaleTax::Add() и CSaleTaxRate::Add() с TAX_LOCATION. Кеш TAX_LOCATION не сбрасывается сам."
tags: [bitrix, sale, taxes, vat, location, csaletax]
---

# Налоги заказа и отличие от НДС товара

## Описание

Сумма налога зависит от местоположения, настроек налогов, привязок ставок, налоговых данных товаров, состава и стоимости корзины. Стоимость доставки влияет на сумму налога только если в настройках модуля включен налог на доставку и стоимость доставки больше нуля.

Расчет налогов заказа и расчет НДС товара используют данные корзины, но зависят от разных настроек. Модуль `catalog` хранит ставку НДС товара и признак включения НДС в цену; позиция корзины хранит ставку в `VAT_RATE`, а признак — в `VAT_INCLUDED`. Объект заказа получает сумму НДС из корзины, и в этом режиме `Order::getTaxValue()` возвращает сумму НДС. Если НДС товара не используется, модуль `sale` выбирает налоговые ставки по сайту, типу плательщика и значению свойства `IS_LOCATION4TAX`.

Местоположение для налогов не определяет ставку НДС товара.

## Границы

- Покрывает: налоги заказа по местоположению, `CSaleTax`, `CSaleTaxRate`, `TAX_LOCATION`, `Order::getTaxValue()`, `CSaleOrderTax::GetList()`.
- Не покрывает: НДС товара в каталоге и заполнение местоположения.
- Смежное — `@docs/modules/sale/locations/order-properties.md`: заполнение налогового местоположения; `@docs/modules/sale/locations/overview.md`: адрес и регион заказа.

## Как выбрать

- Если нужен НДС товара — настройки модуля `catalog` и поля `VAT_RATE`, `VAT_INCLUDED` корзины.
- Если нужен налог заказа по региону — `CSaleTax` и `CSaleTaxRate` со списком `TAX_LOCATION`.
- Если нужны сохраненные строки налога — `CSaleOrderTax::GetList()`.

## Параметры

- `CSaleTax::Add()`, `Update()`, `Delete()`, `GetByID()`, `GetList()` — налог сайта.
- `CSaleTaxRate::Add()`, `Update()`, `Delete()`, `GetByID()`, `GetList()` — ставка налога.
- `CSaleOrderTax::GetList()` — рассчитанные строки налога заказа.
- `Order::doFinalAction(true)` — применить скидки, обновить налоги и пересчитать суммы.
- `Order::getTaxValue()` — итоговая сумма налога в валюте заказа.
- `CSaleTaxRate::Add($fields, ['EXPECT_LOCATION_CODES' => true])` — ставка с местоположениями по строковым кодам.

Поля ставки: `VALUE` — значение, `IS_PERCENT` — `Y` для процентов, `IS_IN_PRICE` — включение налога в цену, `APPLY_ORDER` — порядок применения, `TAX_LOCATION` — список местоположений (`LOCATION_TYPE` `L` — местоположение, `G` — группа).

## Пример

```php
$taxId = \CSaleTax::Add([
    'LID' => SITE_ID,
    'NAME' => 'Региональный налог',
    'CODE' => 'REGIONAL_TAX',
    'DESCRIPTION' => 'Налог для выбранного региона',
]);

if (!$taxId)
{
    throw new \RuntimeException('Не удалось создать налог');
}

$taxRateId = \CSaleTaxRate::Add(
    [
        'TAX_ID' => $taxId,
        'PERSON_TYPE_ID' => $personTypeId,
        'VALUE' => 5,
        'IS_PERCENT' => 'Y',
        'IS_IN_PRICE' => 'N',
        'ACTIVE' => 'Y',
        'APPLY_ORDER' => 100,
        'TAX_LOCATION' => [
            [
                'LOCATION_ID' => $taxLocationCode,
                'LOCATION_TYPE' => 'L',
            ],
        ],
    ],
    ['EXPECT_LOCATION_CODES' => true]
);

if (!$taxRateId)
{
    throw new \RuntimeException('Не удалось создать налоговую ставку');
}
```

Пересчет и проверка:

```php
$result = $order->doFinalAction(true);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$taxValue = $order->getTaxValue();

$result = $order->save();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Разбивка сохраненных строк налога:

```php
$taxRows = [];

$taxResult = \CSaleOrderTax::GetList(
    ['APPLY_ORDER' => 'ASC'],
    ['ORDER_ID' => $orderId]
);

while ($tax = $taxResult->Fetch())
{
    $taxRows[] = [
        'NAME' => $tax['TAX_NAME'],
        'RATE' => (float) $tax['VALUE'],
        'AMOUNT' => (float) $tax['VALUE_MONEY'],
    ];
}
```

Опция `EXPECT_LOCATION_CODES` сообщает методу, что в `LOCATION_ID` переданы строковые коды справочника. Без этой опции метод преобразует числовые идентификаторы в коды.

## Антипаттерны

### ❌ Создание или изменение ставки НДС товара через налоговые классы `sale`
**Почему плохо:** ставка НДС товара принадлежит модулю `catalog`, изменение через `sale` рассинхронизирует корзину и каталог.
**Как надо:** использовать сценарии настройки НДС модуля `catalog`.

### ❌ Задание налогового местоположения после первого расчета налогов
**Почему плохо:** объект заказа кеширует код в поле `TAX_LOCATION` и не сбрасывает его при последующем изменении свойства.
**Как надо:** задавать местоположение до вызова `getTaxLocation()` и `doFinalAction(true)`, а для сохраненного заказа — перезагружать `Order` в новый объект.

### ❌ Проверка доступности ставки через сохранение заказа
**Почему плохо:** ошибка обнаруживается уже после записи, а часть данных остается измененной.
**Как надо:** проверять код местоположения, свойства и результат расчета до `save()`.

### ❌ Использование `CSaleTax` там, где есть сценарий D7
**Почему плохо:** классы классического API остаются только для случаев, где D7 не предоставляет полного сценария настройки или чтения.
**Как надо:** применять их осознанно и не строить на них новую архитектуру налогов.

## Исключения и legacy

- `CSaleTax`, `CSaleTaxRate`, `CSaleOrderTax` — классический API; применяйте осознанно там, где D7 не дает полного сценария налогов.

## Чек-лист

- [ ] Ставка НДС товара меняется через настройки `catalog`, а не классами `sale`?
- [ ] Налоговое местоположение задается до `getTaxLocation()` и `doFinalAction(true)`?
- [ ] Для строковых кодов местоположений передан `EXPECT_LOCATION_CODES`?
- [ ] После расчета вызывается `Order::save()` с проверкой `isSuccess()`?
- [ ] `CSaleTax` используется только там, где D7 не покрывает сценарий?

## Связанные разделы

- @docs/modules/sale/locations/overview.md — адрес и регион заказа.
- @docs/modules/sale/locations/order-properties.md — заполнение налогового местоположения.
- @docs/modules/sale/properties/overview.md — свойства заказа и их типы.
