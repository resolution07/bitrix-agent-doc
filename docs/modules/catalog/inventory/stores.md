---
title: "Склады и поставщики"
description: "CCatalogStore::Add с адресом и флагами выдачи и отгрузки, список складов через StoreTable, создание поставщика CCatalogContractor::add для юрлица и физлица."
ai_summary: "Склад создают через CCatalogStore::Add с обязательным ADDRESS и флагами ISSUING_CENTER и SHIPPING_CENTER, список получают через StoreTable::getList. Поставщика создают CCatalogContractor::add с PERSON_TYPE и реквизитами; в Битрикс24 поставщики ведутся в CRM."
tags: [bitrix, catalog, stores, contractors, inventory]
---

# Склады и поставщики

## Описание

Склад хранит информацию о месте учета товара: название, адрес, контакты,
режим работы. Склад может быть обычным складом, пунктом выдачи заказов
или центром отгрузки.

**Создание склада.** Вызывают `CCatalogStore::Add()` с параметрами:
`TITLE` (название), `ACTIVE`, `ADDRESS` (обязательный фактический адрес),
`PHONE`, `EMAIL`, `SCHEDULE`. Дополнительно: `ISSUING_CENTER = 'Y'` — пункт
выдачи, `SHIPPING_CENTER = 'Y'` — центр отгрузки, `SITE_ID`, `CODE`, `SORT`.
Метод возвращает идентификатор склада или `false`; при добавлении он сам
заполняет даты создания и изменения, а без `USER_ID` использует текущего
пользователя.

**Список складов** получают через `\Bitrix\Catalog\StoreTable::getList()`
с `select`, `filter` (например, `=ACTIVE => 'Y'`) и `order`.

**Поставщик** — контрагент, от которого поступают товары. В приходных
документах его указывают в `CONTRACTOR_ID`. Классический источник актуален
для «1С-Битрикс: Управление сайтом», когда складской учет работает без CRM.
В «1С-Битрикс24» поставщиков создают в CRM как контакты и компании отдельной
категории.

Создание через `CCatalogContractor::add()`: `PERSON_TYPE` задает юридическое
(`CONTRACTOR_JURIDICAL`, обязательное `COMPANY`) или физическое лицо
(`CONTRACTOR_INDIVIDUAL`, обязательное `PERSON_NAME`). Общие поля: `EMAIL`,
`PHONE`, `COUNTRY`, `CITY`, `ADDRESS`, `INN`, `KPP`.

## Границы

- Покрывает: `CCatalogStore::Add()` с `ADDRESS` и флагами, список через `StoreTable::getList()`, создание поставщика `CCatalogContractor::add()`.
- Не покрывает: поля и остатки складов, приходные документы.
- Поля складов — `@docs/modules/catalog/architecture/stores.md`; документы — `@docs/modules/catalog/inventory/documents.md`.

## Как выбрать

- Проект на «1С-Битрикс24» — поставщика создают в CRM.
- Проект без CRM — поставщика создают через `CCatalogContractor::add()`.

## Параметры

- `CCatalogStore::Add()`: `TITLE`, `ACTIVE`, `ADDRESS`, `PHONE`, `EMAIL`,
  `SCHEDULE`, `ISSUING_CENTER`, `SHIPPING_CENTER`, `SITE_ID`, `CODE`, `SORT`.
- `StoreTable::getList()`: `select`, `filter`, `order`.
- `CCatalogContractor::add()`: `PERSON_TYPE`, `COMPANY` / `PERSON_NAME`,
  реквизиты.

## Пример

```php
$storeId = \CCatalogStore::Add([
    'TITLE'           => 'Основной склад',
    'ACTIVE'          => 'Y',
    'ADDRESS'         => 'Москва, ул. Складская, 1',
    'PHONE'           => '+7 495 000-00-00',
    'EMAIL'           => 'store@example.ru',
    'SCHEDULE'        => 'Пн-Пт 09:00-18:00',
    'ISSUING_CENTER'  => 'Y',
    'SHIPPING_CENTER' => 'Y',
    'SITE_ID'         => 's1',
    'CODE'            => 'main-store',
    'SORT'            => 100,
]);

if (!$storeId)
{
    global $APPLICATION;
    $exception = $APPLICATION->GetException();
    $message = $exception ? $exception->GetString() : 'Не удалось создать склад';

    throw new \RuntimeException($message);
}
```

```php
$contractorId = \CCatalogContractor::add([
    'PERSON_TYPE' => CONTRACTOR_JURIDICAL,
    'COMPANY'     => 'ООО "Поставщик"',
    'EMAIL'       => 'supplier@example.ru',
    'PHONE'       => '+7 495 111-22-33',
    'COUNTRY'     => 'Россия',
    'CITY'        => 'Москва',
    'ADDRESS'     => 'Москва, ул. Поставщиков, 10',
    'INN'         => '7700000000',
    'KPP'         => '770001001',
]);
```

## Антипаттерны

### ❌ Создание склада без `ADDRESS`
**Почему плохо:** адрес обязателен, метод вернет `false`, а последующие
документы не найдут склад.
**Как надо:** всегда передавать фактический адрес.

### ❌ `CCatalogContractor::add()` при поставщиках в CRM
**Почему плохо:** класс не создает и не обновляет поставщиков, если они
хранятся в CRM или другом источнике.
**Как надо:** создавать поставщика в собственном источнике
(в Битрикс24 — контакт или компания CRM).

### ❌ Игнорирование `SITE_ID` и `CODE` склада
**Почему плохо:** склад нельзя однозначно выбрать в документах и фильтрах
многосайтового проекта.
**Как надо:** задавать `SITE_ID` и уникальный `CODE`.

## Чек-лист

- [ ] У склада передан обязательный `ADDRESS`?
- [ ] Флаги `ISSUING_CENTER` и `SHIPPING_CENTER` соответствуют роли склада?
- [ ] `SITE_ID` и уникальный `CODE` заданы в многосайтовом проекте?
- [ ] Поставщик создается в том источнике, где он хранится: CRM или `CCatalogContractor`?
- [ ] `PERSON_TYPE` соответствует набору обязательных реквизитов?

## Связанные разделы

- @docs/modules/catalog/architecture/stores.md — поля складов и остатков.
- @docs/modules/catalog/inventory/documents.md — приход и перемещение.
- @docs/modules/catalog/inventory/stock-direct.md — остатки по складам.
