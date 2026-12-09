---
title: "Свойства заказа: устройство и выбор API"
description: "Уровни настройки и значения свойства, типы плательщика, форматы TYPE и правила передачи значений в setValue."
ai_summary: "Настройка свойства лежит в OrderPropsTable, значение заказа — в PropertyValue, коллекция значений — PropertyValueCollection. Поле TYPE задает формат: STRING, NUMBER, Y/N, ENUM, FILE, DATE, LOCATION, ADDRESS, UF. Флаги IS_EMAIL, IS_PHONE, IS_LOCATION ищут поле по роли."
tags: [bitrix, sale, properties, ordertable, persontype, types]
---

# Свойства заказа: устройство и выбор API

## Описание

Свойства заказа хранят данные, которые относятся ко всему заказу: имя покупателя, телефон, email, адрес доставки, ИНН и другие поля оформления. Набор полей зависит от типа плательщика.

У свойства заказа есть настройка и значение. Настройка описывает поле и хранится в `Bitrix\Sale\Property` и `Bitrix\Sale\Internals\OrderPropsTable`: название, код, тип, группа, обязательность, тип плательщика и служебные флаги. Значение одного свойства в объекте заказа — `Bitrix\Sale\PropertyValue`, коллекция значений для выбранного типа плательщика — `PropertyValueCollection`, сохраненное значение — `OrderPropsValueTable`.

Свойство проходит четыре этапа: администратор или скрипт создает свойство для типа плательщика, форма получает набор активных свойств, код передает введенные данные в элементы коллекции, `Order::save()` сохраняет заказ и значения.

## Границы

- Покрывает: уровни настройки и значения, `OrderPropsTable`, `PropertyValue`, `PropertyValueCollection`, типы `TYPE` и служебные флаги.
- Не покрывает: создание настройки свойства и заполнение нового заказа.
- Смежное — `@docs/modules/sale/properties/settings.md` и `@docs/modules/sale/properties/fill-new-order.md`.

## Как выбрать

- Нужна настройка свойства — `OrderPropsGroupTable` и `OrderPropsTable`.
- Нужно значение в заказе — `Order` и коллекция свойств.
- Нужны файлы из формы — `setValuesFromPost()`.
- Нужен служебный отчет — `OrderPropsTable` и `OrderPropsValueTable`.

## Параметры

Выбор API по задаче:

- создать настройку свойства — `OrderPropsGroupTable`, `OrderPropsTable`;
- прочитать или изменить значение в заказе — `Order`, `PropertyValueCollection`, `PropertyValue`;
- принять значения и файлы из формы — `PropertyValueCollection::setValuesFromPost()`;
- получить служебный отчет — `OrderPropsTable`, `OrderPropsValueTable`;
- добавить собственный тип — `Input\Base`, `Input\Manager`, событие `registerInputTypes`.

Типы `TYPE`: `STRING`, `NUMBER`, `Y/N`, `ENUM`, `FILE`, `DATE`, `LOCATION`, `ADDRESS`, `UF`. Для `ENUM` варианты хранятся в `OrderPropsVariantTable`, флаг `MULTIPLE = Y` разрешает несколько значений.

Что передавать в `setValue()`: для `STRING`, `NUMBER`, `DATE` — одно значение нужного формата; для `Y/N` — строку `Y` или `N`; для `LOCATION` — внутренний код, а не название; для `MULTIPLE = Y` — массив значений; для `FILE`, `ADDRESS`, `UF` — структуру, которую ожидает обработчик типа.

## Пример

Получение активных настроек свойств типа плательщика:

```php
use Bitrix\Main\Loader;
use Bitrix\Sale\Internals\OrderPropsTable;

if (!Loader::includeModule('sale'))
{
    throw new \RuntimeException('Модуль sale не установлен');
}

$personTypeId = 1;

$properties = OrderPropsTable::getList([
    'select' => [
        'ID',
        'NAME',
        'CODE',
        'TYPE',
        'REQUIRED',
        'MULTIPLE',
        'PROPS_GROUP_ID',
        'SORT',
    ],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=ACTIVE' => 'Y',
        '=ENTITY_TYPE' => 'ORDER',
    ],
    'order' => [
        'PROPS_GROUP_ID' => 'ASC',
        'SORT' => 'ASC',
        'ID' => 'ASC',
    ],
])->fetchAll();
```

Тип плательщика определяет доступные свойства. Сначала вызовите `Order::setPersonTypeId()`, затем получите коллекцию через `Order::getPropertyCollection()`. Свойство связано с сайтом косвенно: сайт связан с типом плательщика, а `PERSON_TYPE_ID` связывает свойство с этим типом.

## Антипаттерны

### ❌ Прямая запись значения в `OrderPropsValueTable`
**Почему плохо:** запись обходит объект заказа, его проверки и связанные расчеты доставки и налогов.
**Как надо:** менять значение через `PropertyValueCollection` и сохранять заказ.

### ❌ Приведение всех значений к строке перед `setValue()`
**Почему плохо:** для `ENUM`, `MULTIPLE`, `FILE` и `ADDRESS` контракт значения другой, проверка вернет ошибку.
**Как надо:** читать `TYPE` и `MULTIPLE` из настройки и передавать значение нужного формата.

### ❌ Поиск свойства только по условному коду
**Почему плохо:** коды `EMAIL`, `PHONE`, `LOCATION`, `ADDRESS` — соглашение проекта, а не системные значения, в другом типе плательщика их может не быть.
**Как надо:** искать настройку по служебному флагу `IS_EMAIL`, `IS_PHONE`, `IS_LOCATION` и подобным.

### ❌ Создание типа плательщика только через `PersonTypeTable::add()`
**Почему плохо:** получится неполная настройка без привязки к сайту, и свойства не будут доступны.
**Как надо:** создавать тип и привязывать его к сайту через `PersonTypeSiteTable`.

## Чек-лист

- [ ] Значение меняется через коллекцию, а не прямой записью в таблицу?
- [ ] Значение соответствует `TYPE` и `MULTIPLE`?
- [ ] Служебная роль ищется по флагу `IS_EMAIL` или `IS_PHONE`, а не по коду?
- [ ] Коллекция получена после `setPersonTypeId()`?
- [ ] Для `LOCATION` передан внутренний код?

## Связанные разделы

- @docs/modules/sale/properties/settings.md — группы, варианты, связи и удаление настройки.
- @docs/modules/sale/properties/fill-new-order.md — заполнение свойств нового заказа.
- @docs/modules/sale/properties/value-types.md — форматы значений по типам.
