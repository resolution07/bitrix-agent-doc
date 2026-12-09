---
title: "Создание статуса заказа или отгрузки"
description: "Добавление собственного статуса через StatusTable и локализованного названия через StatusLangTable с типом заказа или отгрузки."
ai_summary: "Статус создают через StatusTable::add() с кодом ID и типом TYPE_ORDER или TYPE_SHIPMENT, затем добавляют название в StatusLangTable для языка LID. Статус не обязателен, если хватает стандартных."
tags: [bitrix, sale, settings, statuses, statuslang, orm]
---

# Создание статуса заказа или отгрузки

## Описание

Статусы задают этапы обработки. Для заказа используйте тип `\Bitrix\Sale\Internals\StatusTable::TYPE_ORDER`, для доставки — `\Bitrix\Sale\Internals\StatusTable::TYPE_SHIPMENT`.

Статус не обязателен для первого заказа, если хватает стандартных статусов. Добавьте собственный статус, если бизнес-процессу нужен отдельный этап обработки.

Статус и его название хранятся отдельно. Чтобы статус отображался в интерфейсе, добавьте языковую запись через `StatusLangTable`.

## Границы

- Покрывает: `StatusTable::add()`, константы `TYPE_ORDER` и `TYPE_SHIPMENT`, добавление названия через `StatusLangTable`.
- Не покрывает: права на переходы и смену статуса заказа.
- Смежное — `@docs/modules/sale/orders/statuses.md`, `@docs/modules/sale/permissions/status-matrix.md`.

## Как выбрать

- Хватает стандартных статусов — собственный не создавать.
- Нужен отдельный этап обработки — добавить через `StatusTable::add()`.
- Статус относится к отгрузке — передавать `TYPE_SHIPMENT`.

## Параметры

Параметры `StatusTable::add()`:

- `ID` — код статуса, в примере `VP`.
- `TYPE` — тип статуса: заказ или отгрузка.
- `NOTIFY` — признак отправки уведомления при смене статуса.
- `COLOR` — цвет статуса в интерфейсе.

Параметры `StatusLangTable::add()`:

- `STATUS_ID` — код статуса.
- `LID` — код языка.
- `NAME` — название статуса.
- `DESCRIPTION` — описание статуса.

## Пример

```php
$statusId = 'VP';
$status = \Bitrix\Sale\Internals\StatusTable::getById($statusId)->fetch();

if (!$status)
{
    $result = \Bitrix\Sale\Internals\StatusTable::add([
        'ID' => $statusId,
        'TYPE' => \Bitrix\Sale\Internals\StatusTable::TYPE_ORDER,
        'SORT' => 200,
        'NOTIFY' => 'Y',
        'COLOR' => '#F2C94C',
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Название статуса:

```php
$statusLang = \Bitrix\Sale\Internals\StatusLangTable::getByPrimary([
    'STATUS_ID' => $statusId,
    'LID' => 'ru',
])->fetch();

if (!$statusLang)
{
    $result = \Bitrix\Sale\Internals\StatusLangTable::add([
        'STATUS_ID' => $statusId,
        'LID' => 'ru',
        'NAME' => 'Проверяется менеджером',
        'DESCRIPTION' => 'Заказ ожидает проверки менеджером',
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

После добавления языковой записи статус отображается на русском языке с названием «Проверяется менеджером».

## Антипаттерны

### ❌ Создание статуса без языковой записи
**Почему плохо:** в интерфейсе и письмах статус отображается кодом, а не названием.
**Как надо:** добавить запись в `StatusLangTable` для каждого языка сайта.

### ❌ Статус отгрузки с типом заказа
**Почему плохо:** `DeliveryStatus` работает только со статусами типа `D`, и переход отгрузки будет недоступен.
**Как надо:** явно передавать `TYPE_SHIPMENT` для статусов отгрузки.

## Чек-лист

- [ ] Для статуса отгрузки передан `TYPE_SHIPMENT`?
- [ ] Добавлена языковая запись в `StatusLangTable` для каждого языка сайта?
- [ ] Проверяется существование статуса через `getById()` перед добавлением?
- [ ] Проверяется ли `isSuccess()` результата `add()`?

## Связанные разделы

- @docs/modules/sale/orders/statuses.md — статусы заказа и отгрузки.
- @docs/modules/sale/permissions/status-matrix.md — права на переходы.
- @docs/modules/sale/reference/settings-fields.md — поля `StatusTable`.
