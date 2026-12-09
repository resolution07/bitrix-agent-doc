---
title: "Статусы заказа и отгрузки"
description: "Разделение статусов заказа и отгрузки, поля таблицы StatusTable, флаг TYPE и получение локализованных названий через ORM."
ai_summary: "Заказ и отгрузка проходят разные жизненные циклы, поэтому статусы хранятся раздельно: OrderStatus с кодами N и F, DeliveryStatus с DN и DF. Общие поля статуса лежат в StatusTable с флагом TYPE (O — заказ, D — отгрузка), названия — в StatusLangTable, связанной как STATUS_LANG."
tags: [bitrix, sale, statuses, orderstatus, deliverystatus, orm]
---

# Статусы заказа и отгрузки

## Описание

Статусы показывают, на каком этапе находятся заказ и его отгрузки. Модуль `sale` хранит для них разные типы статусов, потому что заказ и отгрузка проходят разные жизненные циклы. У одного заказа может быть несколько отгрузок, и у каждой отгрузки свой статус.

Статус отгрузки не означает, что заказ оплачен. Статус заказа не заменяет признаки оплаты, отмены, разрешения доставки и списания товаров — эти состояния меняются через соответствующие объекты и методы.

Для операций с заказом или отгрузкой используйте соответствующий объект и класс статусов: `OrderStatus` для заказа или `DeliveryStatus` для отгрузки.

## Границы

- Покрывает: `OrderStatus` с кодами `N` и `F`, `DeliveryStatus` с `DN` и `DF`, `StatusTable`, `StatusLangTable`, флаг `TYPE` и локализованные названия.
- Не покрывает: смену статуса с проверкой прав, матрицу переходов.
- Смена статуса — `@docs/modules/sale/orders/status-change.md`; события — `@docs/modules/sale/orders/events.md`.

## Как выбрать

- Нужен статус заказа — `OrderStatus` и `TYPE_ORDER`; нужен статус отгрузки — `DeliveryStatus` и `TYPE_SHIPMENT`.
- Право перехода проверяется через `getAllowedUserStatuses()`; наличие записи в `StatusTable` прав не подтверждает.

## Параметры

- `Bitrix\Sale\OrderStatus` — статусы заказа, начальный и финальный коды `N` и `F`, доступные пользователю переходы и статусы, с которых разрешена оплата.
- `Bitrix\Sale\DeliveryStatus` — статусы отгрузки, начальный и финальный коды `DN` и `DF`, доступные переходы.
- `Bitrix\Sale\Internals\StatusTable` — общие поля статуса: `ID`, `TYPE`, `SORT`, `NOTIFY`, `COLOR`, `XML_ID`.
- `Bitrix\Sale\Internals\StatusLangTable` — название `NAME` и описание `DESCRIPTION` для языка `LID`.
- `Bitrix\Sale\OrderHistory` — собирает изменения заказа и связанных объектов во время сохранения.
- `Bitrix\Main\EventManager` — регистрирует обработчики событий модуля.

Поле `TYPE` разделяет записи: `O` — заказ, `D` — отгрузка. Используйте константы `StatusTable::TYPE_ORDER` и `StatusTable::TYPE_SHIPMENT` вместо строк. Значение `SORT` по умолчанию — `100`, `NOTIFY` — `Y`.

## Пример

```php
$languageId = 'ru';

$statusResult = \Bitrix\Sale\Internals\StatusTable::getList([
    'select' => [
        'ID',
        'TYPE',
        'SORT',
        'NOTIFY',
        'COLOR',
        'XML_ID',
        'NAME' => 'STATUS_LANG.NAME',
        'DESCRIPTION' => 'STATUS_LANG.DESCRIPTION',
    ],
    'filter' => [
        '=TYPE' => \Bitrix\Sale\Internals\StatusTable::TYPE_ORDER,
        '=STATUS_LANG.LID' => $languageId,
    ],
    'order' => ['SORT' => 'ASC'],
]);

$statuses = [];

while ($status = $statusResult->fetch())
{
    $statuses[$status['ID']] = [
        'NAME' => $status['NAME'],
        'DESCRIPTION' => $status['DESCRIPTION'],
        'NOTIFY' => $status['NOTIFY'],
        'COLOR' => $status['COLOR'],
    ];
}
```

Запрос с фильтром по `STATUS_LANG.LID` возвращает только записи выбранного языка. Составной ключ `StatusLangTable` — код статуса `STATUS_ID` и двухбуквенный код языка `LID`.

## Антипаттерны

### ❌ Проверка права перехода по наличию записи в `StatusTable`
**Почему плохо:** наличие статуса и право пользователя перейти в него — разные условия. Запись в справочнике не учитывает группы пользователя.
**Как надо:** вызывать `OrderStatus::getAllowedUserStatuses()` или `DeliveryStatus::getAllowedUserStatuses()` и проверять целевой код в результате.

### ❌ Строковые литералы `'O'` и `'D'` в фильтрах
**Почему плохо:** при изменении констант или чтении кода смысл строки неочевиден, легко перепутать тип статуса.
**Как надо:** `StatusTable::TYPE_ORDER` и `StatusTable::TYPE_SHIPMENT`.

## Чек-лист

- [ ] Для статусов заказа используется `TYPE_ORDER`, для отгрузки — `TYPE_SHIPMENT`?
- [ ] В фильтрах нет строковых литералов `'O'` и `'D'`?
- [ ] Названия статусов выбираются с фильтром по `STATUS_LANG.LID`?
- [ ] Право перехода проверяется через `getAllowedUserStatuses()`, а не по `StatusTable`?
- [ ] Статус отгрузки не используется как признак оплаты заказа?

## Связанные разделы

- @docs/modules/sale/orders/status-change.md — смена статуса с учетом прав.
- @docs/modules/sale/orders/events.md — события заказа и связанных объектов.
- @docs/modules/sale/orders/notifications.md — связь статуса с уведомлениями.
