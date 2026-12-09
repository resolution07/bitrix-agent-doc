---
title: "Настройка НДС в каталоге"
description: "Создание ставки через Model\\Vat::add, назначение VAT_ID и VAT_INCLUDED товару, список ставок и получение НДС товара через ProductTable."
ai_summary: "НДС хранится в VatTable, товар ссылается на ставку полем VAT_ID, а VAT_INCLUDED показывает включение в цену. Ставку создают через Model\\Vat::add, назначают через Model\\Product::update, читают через VatTable::getList. CCatalogVat::Add устарел."
tags: [bitrix, catalog, vat, settings, taxes]
---

# Настройка НДС в каталоге

## Описание

НДС не хранится в строке цены. Ставка хранится в таблице НДС каталога
`VatTable`. В записи товара есть два поля: `VAT_ID` — идентификатор ставки
из таблицы НДС и `VAT_INCLUDED` — признак того, входит ли НДС в цену товара.

**Создание ставки.** Ставку создают через `\Bitrix\Catalog\Model\Vat::add()`.
Передают `ACTIVE` (активность), `NAME` (название), `RATE` (процент НДС)
и `SORT` (порядок в списке). Метод возвращает объект результата; идентификатор
новой ставки доступен через `$result->getId()`.

**Назначение товару.** Вызывают `\Bitrix\Catalog\Model\Product::update()`
с идентификатором товара и полями `VAT_ID` и `VAT_INCLUDED`. Если
`VAT_INCLUDED = 'Y'`, система считает, что цена уже включает НДС; если `'N'` —
добавляет НДС к цене при расчете.

**Список ставок** получают через `\Bitrix\Catalog\VatTable::getList()`
с фильтром по `ACTIVE` и сортировкой по `SORT`.

**НДС товара** читают в два шага: из `ProductTable` берут `VAT_ID`
и `VAT_INCLUDED`, затем из `VatTable` — ставку по `VAT_ID`.

Классические методы `CCatalogVat::Add()`, `Update()` и `Delete()` устарели,
их не используют в новом коде.

## Границы

- Покрывает: создание ставки `Model\Vat::add()`, назначение `VAT_ID` и `VAT_INCLUDED` через `Model\Product::update()`, список `VatTable::getList()`, чтение НДС товара.
- Не покрывает: единицы измерения и расчет итоговой цены со скидками.
- Поля НДС — `@docs/modules/catalog/architecture/vat-measures.md`; итоговая цена — `@docs/modules/catalog/prices/optimal-price.md`.

## Как выбрать

- НДС уже включен в цену — `VAT_INCLUDED = 'Y'`.
- НДС добавляется к цене при расчете — `VAT_INCLUDED = 'N'`.

## Параметры

- `Model\Vat::add()`: `ACTIVE`, `NAME`, `RATE`, `SORT`.
- `ProductTable::VAT_ID`, `ProductTable::VAT_INCLUDED` — НДС товара.
- `VatTable::getList()`: `select`, `filter`, `order`.
- `Model\Product::update($productId, ['VAT_ID' => ..., 'VAT_INCLUDED' => ...])`.

## Пример

```php
$result = \Bitrix\Catalog\Model\Vat::add([
    'ACTIVE' => 'Y',
    'NAME'   => 'НДС 10%',
    'RATE'   => 10,
    'SORT'   => 100,
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$vatId = $result->getId();
```

```php
$result = \Bitrix\Catalog\Model\Product::update($productId, [
    'VAT_ID'       => $vatId,
    'VAT_INCLUDED' => 'Y',
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ `CCatalogVat::Add()` в новом коде
**Почему плохо:** классические методы устарели и не возвращают объект
результата с ошибками валидации.
**Как надо:** `\Bitrix\Catalog\Model\Vat::add()`.

### ❌ Ставка НДС в свойстве инфоблока
**Почему плохо:** расчет налога и счета читают `VatTable` и `VAT_ID`;
ставка из свойства не применяется.
**Как надо:** создавать ставку в `VatTable` и назначать `VAT_ID` товару.

### ❌ НДС в цене без указания `VAT_INCLUDED`
**Почему плохо:** система добавит налог повторно, и итоговая сумма вырастет.
**Как надо:** явно задавать `VAT_INCLUDED = 'Y'`, если цена уже с НДС.

## Исключения и legacy

- `CCatalogVat::Add()`, `Update()` и `Delete()` устарели; новый код пишут через `\Bitrix\Catalog\Model\Vat`.

## Чек-лист

- [ ] Ставка создана через `Model\Vat::add()`, а не `CCatalogVat::Add()`?
- [ ] Товару назначены `VAT_ID` и `VAT_INCLUDED` через `Model\Product::update()`?
- [ ] `VAT_INCLUDED` задан явно, если цена уже с НДС?
- [ ] Ставка не хранится в свойстве инфоблока?
- [ ] `VAT_ID` ссылается на существующую запись `VatTable`?

## Связанные разделы

- @docs/modules/catalog/architecture/vat-measures.md — поля НДС и единиц.
- @docs/modules/catalog/settings/measures.md — единицы измерения.
- @docs/modules/catalog/prices/optimal-price.md — расчет итоговой цены.
