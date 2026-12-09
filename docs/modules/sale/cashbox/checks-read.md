---
title: "Чтение чеков и статусы печати"
description: "Поиск чеков заказа, оплаты и отгрузки, поля записи чека, значения статуса печати и получение ссылки на фискальный документ."
ai_summary: "getPrintedChecks() возвращает чеки заказа, CheckManager::getCheckInfo() — чеки конкретной оплаты или отгрузки. Статусы: N ожидает, P в работе, Y успех, E ошибка. Итоговое подтверждение фискализации — только статус Y."
tags: [bitrix, sale, cashbox, checks, status, reporting]
---

# Чтение чеков и статусы печати

## Описание

После загрузки заказа метод `getPrintedChecks()` возвращает объекты `Check`, которые относятся к этому заказу. Если нужно найти чеки конкретной оплаты или отгрузки, используйте `CheckManager::getCheckInfo()`.

Метод принимает объект `Payment` или `Shipment`, который код получил из заказа после сохранения. Он фильтрует чеки по идентификатору документа и типу реестра, поэтому не смешивает чеки заказа и другого типа документов.

Для списка по заказу и собственных отчетов используйте `CheckManager::getList()` или `CashboxCheckTable::getList()`.

## Границы

- Покрывает: `getPrintedChecks()`, `CheckManager::getCheckInfo()` и `getList()`, `CashboxCheckTable`, поля чека, статусы `N`, `P`, `Y`, `E`, ссылку `LINK`.
- Не покрывает: создание чеков и повтор ошибок печати.
- Смежное — `@docs/modules/sale/cashbox/checks-create.md`: создание чеков; `@docs/modules/sale/cashbox/checks-errors.md`: обработка ошибок и повтор печати.

## Как выбрать

- Если нужны чеки заказа — `getPrintedChecks()`; если чеки оплаты или отгрузки — `CheckManager::getCheckInfo()`.
- Если нужен один чек по идентификатору — `CheckManager::getObjectById()`.
- Если нужен отчет по многим заказам — `CheckManager::getList()` или `CashboxCheckTable::getList()`.
- Если нужна ссылка на успешно напечатанный чек — `getLastPrintableCheckInfo()`.

## Параметры

Поля записи чека:

- `ORDER_ID` — идентификатор заказа.
- `PAYMENT_ID` — идентификатор основной оплаты.
- `SHIPMENT_ID` — идентификатор основной отгрузки.
- `CASHBOX_ID` — касса, выбранная для печати.
- `TYPE` — строковый тип чека.
- `STATUS` — состояние печати.
- `EXTERNAL_UUID` — идентификатор чека во внешнем сервисе.
- `ERROR_MESSAGE` — последнее сообщение об ошибке.

Значения `STATUS`: `N` — чек ожидает печати, `P` — обработчик начал печать или проверку, `Y` — касса подтвердила успешную печать, `E` — обработчик вернул ошибку.

Для одного чека по идентификатору используйте `CheckManager::getObjectById($checkId)`: метод возвращает объект нужного класса или `null`.

## Пример

```php
use Bitrix\Sale\Cashbox\CheckManager;

foreach ($order->getPrintedChecks() as $check)
{
    echo sprintf(
        "%d: %s, status=%s\n",
        $check->getField('ID'),
        $check->getField('TYPE'),
        $check->getField('STATUS')
    );
}

$checkInfo = CheckManager::getCheckInfo($payment);

foreach ($checkInfo as $checkId => $check)
{
    echo sprintf(
        "%d: %s, %s %s, status=%s\n",
        $checkId,
        $check['TYPE_NAME'],
        $check['SUM'],
        $check['CURRENCY'],
        $check['STATUS']
    );
}
```

Список чеков заказа для отчета:

```php
$checks = CheckManager::getList([
    'select' => [
        'ID', 'ORDER_ID', 'PAYMENT_ID', 'SHIPMENT_ID', 'CASHBOX_ID',
        'TYPE', 'STATUS', 'SUM', 'CURRENCY', 'EXTERNAL_UUID',
        'DATE_CREATE', 'DATE_PRINT_START', 'DATE_PRINT_END', 'ERROR_MESSAGE',
    ],
    'filter' => [
        '=ORDER_ID' => $order->getId(),
    ],
    'order' => [
        'ID' => 'ASC',
    ],
]);

$checkRows = $checks->fetchAll();
```

Ссылка на успешно напечатанный чек:

```php
$checkInfo = CheckManager::getLastPrintableCheckInfo($payment);

if ($checkInfo === [])
{
    throw new \RuntimeException('У оплаты нет успешно напечатанного чека');
}

$checkUrl = (string)($checkInfo['LINK'] ?? '');

if ($checkUrl === '')
{
    throw new \RuntimeException('Касса не предоставила ссылку на чек');
}
```

Пустая ссылка не означает ошибку печати: обработчик может не сохранить `LINK_PARAMS` или не поддерживать публичный URL.

## Антипаттерны

### ❌ Считать статус `P` подтверждением фискализации
**Почему плохо:** `P` означает, что печать или проверка начались; модуль не задает универсальный срок ожидания для этого статуса.
**Как надо:** контролировать работу агента `Manager::updateChecksStatus()`, сверять состояние по внешнему идентификатору и задать порог оповещения.

### ❌ Сборка ссылки на чек из `LINK_PARAMS` вручную
**Почему плохо:** формат параметров определяет обработчик кассы, самостоятельная сборка может дать неверный URL.
**Как надо:** использовать `LINK` из `getLastPrintableCheckInfo()` или `$check->getUrl()`.

### ❌ Вывод ссылки на чек без проверки прав на заказ
**Почему плохо:** ссылка раскрывает фискальные данные чужого заказа.
**Как надо:** проверять принадлежность заказа пользователю перед выводом.

### ❌ Изменение `STATUS` через ORM
**Почему плохо:** прямой `update()` обходит журнал, связи и события жизненного цикла чека.
**Как надо:** использовать `CheckManager::reprint()` и штатные методы обработчика.

## Чек-лист

- [ ] Чеки оплаты или отгрузки читаются через `getCheckInfo()` с объектом из загруженного заказа?
- [ ] Статус `Y` используется как единственное подтверждение успешной фискализации?
- [ ] Ссылка берется из `LINK` или `$check->getUrl()`, а не собирается из `LINK_PARAMS`?
- [ ] Перед выводом ссылки на чек проверяется принадлежность заказа пользователю?
- [ ] Списки чеков выбираются с `select` и `filter` по `ORDER_ID`?

## Связанные разделы

- @docs/modules/sale/cashbox/checks-create.md — создание чеков.
- @docs/modules/sale/cashbox/checks-errors.md — обработка ошибок и повтор печати.
- @docs/modules/sale/cashbox/events.md — события касс и чеков.
