---
title: "Типы цен и права доступа"
description: "Базовый тип цены через GroupTable::getBasePriceType, создание оптового типа CCatalogGroup::Add, список типов и проверка прав GroupAccessTable."
ai_summary: "В каталоге только один базовый тип цены, его возвращает GroupTable::getBasePriceType(). Новые типы создают через CCatalogGroup::Add с USER_GROUP и USER_GROUP_BUY, права проверяют через GroupAccessTable по ACCESS_VIEW и ACCESS_BUY."
tags: [bitrix, catalog, price-types, access, groups]
---

# Типы цен и права доступа

## Описание

Сначала настраивают типы цен. Без прав на тип цены пользователь видит товар,
но не видит цену и не может оформить заказ. В торговом каталоге только один
тип цены может быть базовым: он всегда есть в системе и его нельзя удалить.
Для дополнительных типов цен указывают `BASE` равным `N`.

**Базовый тип цены** чаще всего хранит розничную цену. Метод
`\Bitrix\Catalog\GroupTable::getBasePriceType()` вызывают без параметров,
он возвращает массив с полями типа цены. Идентификатор из поля `ID` передают
в `CATALOG_GROUP_ID` при добавлении цены.

**Новый тип цены** создают классическим методом `CCatalogGroup::Add()`:
он сразу задает тип цены, языковые названия и права групп. Параметры:
`NAME` (внутренний код), `BASE`, `SORT`, `USER_GROUP` (кто видит цены),
`USER_GROUP_BUY` (кто может покупать), `USER_LANG` (названия для языков).

**Список типов** возвращает `GroupTable::getList()` — без языковых названий
и прав.

**Доступ** проверяют через `\Bitrix\Catalog\GroupAccessTable`. Права хранятся
в поле `ACCESS`: `ACCESS_VIEW` — пользователь видит цену этого типа,
`ACCESS_BUY` — может купить по ней. Доступ к цене проверяют отдельно
от флага `AVAILABLE`: товар может быть доступен по остатку, но недоступен
пользователю без доступа к нужному типу цены.

## Границы

- Покрывает: базовый тип цены `GroupTable::getBasePriceType()`, создание типа `CCatalogGroup::Add()`, список `GroupTable::getList()`, права `GroupAccessTable` с `ACCESS_VIEW` и `ACCESS_BUY`.
- Не покрывает: поля цен и правила выбора цены для покупателя.
- Поля цен — `@docs/modules/catalog/architecture/prices.md`; выбор цены — `@docs/modules/catalog/architecture/price-selection.md`.

## Как выбрать

- Нужна только розничная цена — достаточно базового типа цены.
- Нужен оптовый тип с отдельными правами — создают тип через `CCatalogGroup::Add()`.

## Параметры

- `GroupTable::getBasePriceType()` — базовый тип цены.
- `CCatalogGroup::Add()` — создание типа с правами и названиями.
- `GroupTable::getList()` — список типов цен.
- `GroupAccessTable::getList()` — права по `CATALOG_GROUP_ID`.
- `ACCESS_VIEW`, `ACCESS_BUY` — уровни доступа.

## Пример

```php
$basePriceType = \Bitrix\Catalog\GroupTable::getBasePriceType();

if (!$basePriceType)
{
    throw new \RuntimeException('Базовый тип цен не найден');
}

$basePriceTypeId = (int)$basePriceType['ID'];
```

```php
$wholesalePriceTypeId = \CCatalogGroup::Add([
    'NAME' => 'WHOLESALE',
    'BASE' => 'N',
    'SORT' => 200,
    'USER_GROUP' => [2],
    'USER_GROUP_BUY' => [8],
    'USER_LANG' => [
        'ru' => 'Оптовая цена',
        'en' => 'Wholesale price',
    ],
]);

if (!$wholesalePriceTypeId)
{
    global $APPLICATION;
    $exception = $APPLICATION->GetException();
    $message = $exception ? $exception->GetString() : 'Не удалось создать тип цены';

    throw new \RuntimeException($message);
}
```

## Антипаттерны

### ❌ Проверка `AVAILABLE` без проверки прав на тип цены
**Почему плохо:** товар доступен по остатку, но цена недоступна группе —
покупатель не сможет оформить заказ.
**Как надо:** проверять `GroupAccessTable` на `ACCESS_VIEW` и `ACCESS_BUY`.

### ❌ Второй базовый тип цены
**Почему плохо:** базовый тип один, он участвует в пересчете зависимых цен
и округлении; второй ломает расчет.
**Как надо:** указывать `BASE = 'N'` для новых типов.

### ❌ `GroupTable::getList()` для получения названий на языках
**Почему плохо:** ORM-таблица не содержит языковых названий — они лежат
в `GroupLangTable`.
**Как надо:** читать названия через `GroupLangTable` или создавать тип
через `CCatalogGroup::Add()`.

## Чек-лист

- [ ] Базовый тип цены получен через `GroupTable::getBasePriceType()`?
- [ ] У нового типа цены `BASE = 'N'`?
- [ ] Тип создан через `CCatalogGroup::Add()` с `USER_GROUP` и `USER_GROUP_BUY`?
- [ ] Права проверяются по `GroupAccessTable` на `ACCESS_VIEW` и `ACCESS_BUY`?
- [ ] Языковые названия читаются из `GroupLangTable`, а не из `GroupTable`?

## Связанные разделы

- @docs/modules/catalog/architecture/prices.md — поля цен и типов.
- @docs/modules/catalog/architecture/price-selection.md — доступность цен.
- @docs/modules/catalog/prices/product-prices.md — работа с ценами.
