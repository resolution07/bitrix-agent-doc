---
title: "Запросы и агрегаты для отчетов"
description: "Готовые ORM-запросы sale: заказы за период, оплаченные суммы, неоплаченные платежи, отгрузки, товары, статистика покупателя и архив."
ai_summary: "Агрегаты считают через ExpressionField с COUNT и SUM. Фильтр >ORDER_ID исключает непривязанные позиции, а '=SYSTEM' => 'N' убирает системные отгрузки. Крупные выборки листают по возрастанию ID, а не через offset. Архив читают отдельным запросом."
tags: [bitrix, sale, reports, orm, expressionfield, aggregate]
---

# Запросы и агрегаты для отчетов

## Описание

Профильные ORM-таблицы позволяют получить заказы и связанные данные без загрузки объектной модели. Выбирайте сценарий по показателю, который должен содержать отчет.

Для большого периода обрабатывайте строки частями по возрастанию `ID`. После каждой части запоминайте последний идентификатор и добавляйте фильтр `>ID` в следующий запрос — такой переход не требует читать и пропускать все предыдущие строки, как при использовании `offset`.

## Границы

- Покрывает: ORM-запросы `OrderTable`, `PaymentTable`, `ShipmentTable`, `BasketTable`, `BuyerStatistic`, `Archive\Manager`, `ExpressionField` с `COUNT` и `SUM`, листание по `>ID`.
- Не покрывает: проверку и оптимизацию результата, настройку прав доступа.
- Проверка результата — `@docs/modules/sale/orders/reports-quality.md`; статистика покупателя — `@docs/modules/sale/accounts/statistics.md`.

## Как выбрать

- Одна валюта в отчете — один агрегат; несколько валют — группировка по `CURRENCY` или отдельные запросы.
- Большая выборка — листайте по `>ID` последней строки; `offset` на глубоких страницах читает все предыдущие строки.

## Параметры

- `ExpressionField('ORDER_COUNT', 'COUNT(*)')` — счетчик строк.
- `ExpressionField('ORDER_TOTAL', 'SUM(%s)', ['PRICE'])` — сумма по полю.
- `group` — поля группировки агрегата.
- `'=SYSTEM' => 'N'` — исключить системную отгрузку.
- `'>ORDER_ID' => 0` — исключить позиции, не привязанные к заказу.

## Пример

Заказы за период:

```php
$orders = \Bitrix\Sale\Internals\OrderTable::getList([
    'select' => [
        'ID', 'ACCOUNT_NUMBER', 'DATE_INSERT', 'USER_ID',
        'PRICE', 'CURRENCY', 'PAYED', 'SUM_PAID',
        'DEDUCTED', 'STATUS_ID', 'CANCELED',
    ],
    'filter' => [
        '=LID' => $siteId,
        '=CURRENCY' => $currency,
        '>=DATE_INSERT' => $dateFrom,
        '<DATE_INSERT' => $dateTo,
    ],
    'order' => ['ID' => 'ASC'],
    'limit' => 100,
]);
```

Полностью оплаченные и неотмененные заказы с агрегатами:

```php
use Bitrix\Main\ORM\Fields\ExpressionField;
use Bitrix\Sale\Internals\OrderTable;

$paidSummary = OrderTable::getList([
    'select' => ['ORDER_COUNT', 'ORDER_TOTAL', 'PAID_TOTAL'],
    'filter' => [
        '=LID' => $siteId,
        '=CURRENCY' => $currency,
        '=PAYED' => 'Y',
        '=CANCELED' => 'N',
        '>=DATE_INSERT' => $dateFrom,
        '<DATE_INSERT' => $dateTo,
    ],
    'runtime' => [
        new ExpressionField('ORDER_COUNT', 'COUNT(*)'),
        new ExpressionField('ORDER_TOTAL', 'SUM(%s)', ['PRICE']),
        new ExpressionField('PAID_TOTAL', 'SUM(%s)', ['SUM_PAID']),
    ],
])->fetch();
```

Неоплаченные оплаты со связью `ORDER`:

```php
$payments = \Bitrix\Sale\Internals\PaymentTable::getList([
    'select' => [
        'ID',
        'ORDER_ID',
        'ORDER_ACCOUNT_NUMBER' => 'ORDER.ACCOUNT_NUMBER',
        'PAY_SYSTEM_NAME',
        'SUM',
        'CURRENCY',
        'DATE_BILL',
        'DATE_PAY_BEFORE',
    ],
    'filter' => [
        '=PAID' => 'N',
        '>SUM' => 0,
        '=ORDER.LID' => $siteId,
        '=ORDER.CANCELED' => 'N',
        '>=ORDER.DATE_INSERT' => $dateFrom,
        '<ORDER.DATE_INSERT' => $dateTo,
    ],
    'order' => ['ORDER_ID' => 'ASC', 'ID' => 'ASC'],
    'limit' => 500,
]);
```

Отгрузки без системной записи:

```php
$shipments = \Bitrix\Sale\Internals\ShipmentTable::getList([
    'select' => [
        'ID', 'ORDER_ID',
        'ORDER_ACCOUNT_NUMBER' => 'ORDER.ACCOUNT_NUMBER',
        'STATUS_ID', 'ALLOW_DELIVERY', 'DEDUCTED', 'CANCELED',
        'DELIVERY_ID', 'DELIVERY_NAME', 'PRICE_DELIVERY', 'CURRENCY',
        'TRACKING_NUMBER',
    ],
    'filter' => [
        '=SYSTEM' => 'N',
        '=CANCELED' => 'N',
        '=ORDER.LID' => $siteId,
        '>=ORDER.DATE_INSERT' => $dateFrom,
        '<ORDER.DATE_INSERT' => $dateTo,
    ],
    'limit' => 500,
]);
```

Показатели по товарам:

```php
use Bitrix\Main\ORM\Fields\ExpressionField;
use Bitrix\Sale\Internals\BasketTable;

$productSummary = BasketTable::getList([
    'select' => ['PRODUCT_ID', 'NAME', 'CURRENCY', 'QUANTITY_TOTAL', 'ROW_TOTAL'],
    'filter' => [
        '>ORDER_ID' => 0,
        '=CURRENCY' => $currency,
        '=ORDER.LID' => $siteId,
        '=ORDER.CANCELED' => 'N',
        '>=ORDER.DATE_INSERT' => $dateFrom,
        '<ORDER.DATE_INSERT' => $dateTo,
    ],
    'runtime' => [
        new ExpressionField('QUANTITY_TOTAL', 'SUM(%s)', ['QUANTITY']),
        new ExpressionField('ROW_TOTAL', 'SUM(%s * %s)', ['PRICE', 'QUANTITY']),
    ],
    'group' => ['PRODUCT_ID', 'NAME', 'CURRENCY'],
    'order' => ['QUANTITY_TOTAL' => 'DESC'],
    'limit' => 20,
]);
```

Статистика покупателя и архив:

```php
$buyerStatistic = \Bitrix\Sale\BuyerStatistic::getList([
    'select' => [
        'USER_ID', 'LID', 'CURRENCY', 'LAST_ORDER_DATE',
        'SUM_PAID', 'COUNT_FULL_PAID_ORDER', 'COUNT_PART_PAID_ORDER',
    ],
    'filter' => [
        '=USER_ID' => $userId,
        '=LID' => $siteId,
        '=CURRENCY' => $currency,
    ],
    'limit' => 1,
])->fetch();

$archivedOrders = \Bitrix\Sale\Archive\Manager::getList([
    'select' => [
        'ID', 'ORDER_ID', 'ACCOUNT_NUMBER', 'DATE_INSERT', 'USER_ID',
        'PRICE', 'SUM_PAID', 'CURRENCY', 'PAYED', 'DEDUCTED',
        'STATUS_ID', 'CANCELED',
    ],
    'filter' => [
        '=LID' => $siteId,
        '=CURRENCY' => $currency,
        '>=DATE_INSERT' => $dateFrom,
        '<DATE_INSERT' => $dateTo,
    ],
    'order' => ['ID' => 'ASC'],
    'limit' => 500,
]);
```

## Антипаттерны

### ❌ Агрегат по нескольким валютам в одном поле
**Почему плохо:** `ORDER_TOTAL` и `PAID_TOTAL` имеют смысл только внутри одной валюты, сложение без курса искажает отчет.
**Как надо:** группировать по `CURRENCY` или выполнять отдельный запрос для каждой валюты.

### ❌ Пагинация тяжелого отчета только через `offset`
**Почему плохо:** база читает и пропускает все предыдущие строки, время растет с номером страницы.
**Как надо:** листать по возрастанию `ID` с фильтром `>ID` последней обработанной строки.

### ❌ Join всех связей к `OrderTable` в одном запросе
**Почему плохо:** строки перемножаются: две позиции, две оплаты и две отгрузки дают восемь строк и завышенные агрегаты.
**Как надо:** считать показатели в отдельных сгруппированных запросах и объединять результаты по `ORDER_ID`.

### ❌ Ожидание архивных заказов в `OrderTable`
**Почему плохо:** после архивирования заказ исчезает из `OrderTable`, а позиции — из `BasketTable`.
**Как надо:** добавлять отдельную выборку через `Archive\Manager::getList()` и `getBasketList()`.

## Чек-лист

- [ ] Агрегаты по разным валютам не смешиваются в одном поле?
- [ ] Для больших выборок используется фильтр `>ID`, а не `offset`?
- [ ] Несколько связей к `OrderTable` считаются отдельными запросами?
- [ ] Системные отгрузки исключены фильтром `'=SYSTEM' => 'N'`?
- [ ] Архивные заказы читаются через `Archive\Manager::getList()`?

## Связанные разделы

- @docs/modules/sale/orders/reports.md — источники и параметры.
- @docs/modules/sale/orders/reports-quality.md — проверка и оптимизация.
- @docs/modules/sale/accounts/statistics.md — пересчет статистики покупателя.
