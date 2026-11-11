---
title: "Создание чеков по оплате и отгрузке"
description: "Автоматическое и ручное создание чеков, работа с кассами и ограничениями, типы чеков модуля и защита от дублей при ручном вызове."
ai_summary: "Обычно чек создается автоматически при изменении оплаты или отгрузки. Ручной addByType() вызывают из сервиса проекта после Order::save() с блокировкой и повторным чтением чеков. addByType() не всегда возвращает идентификатор записи."
tags: [bitrix, sale, cashbox, checks, addbytype, idempotency]
---

# Создание чеков по оплате и отгрузке

## Описание

Обычно модуль создает чеки автоматически при изменении состояния оплаты или отгрузки. Явный вызов нужен для сценария под контролем проекта, в котором проект самостоятельно определяет момент и тип фискального документа.

Для ручного создания вызывайте `addByType()` из сервиса проекта после успешного `Order::save()`. Не вызывайте метод напрямую из `OnSalePaymentEntitySaved`: событие срабатывает во время сохранения оплаты, после него `Order::save()` может запустить стандартное создание чеков, и прямой вызов из обработчика создает риск дубля.

Если тип чека должен зависеть от состояния заказа, настроек модуля и схемы расчетов, измените состояние отгрузки в объекте заказа и сохраните весь заказ: при переходе `DEDUCTED` из `N` в `Y` модуль передает отгрузку в `CheckManager::addChecks()`.

## Параметры

- `CheckManager::addByType(array $entities, string $type, ?array $relatedEntities)` — создать чек известного типа. Основные документы — `Payment` или `Shipment`.
- `CheckManager::addChecks(array $entities)` — выбор типа по стандартному сопоставлению или результату события `OnCheckCollateDocuments`.
- `CheckManager::getCheckInfo($paymentOrShipment)` — прочитать чеки документа.
- `CheckManager::reprint($checkId)` — повторить печать после ошибки.
- `CashboxTable::getList()` — конфигурации касс: `ID`, `NAME`, `ACTIVE`, `ENABLED`, `HANDLER`.
- `Manager::getObjectById($cashboxId)` — объект обработчика кассы.
- `Manager::getListWithRestrictions($payment)` — активные кассы, ограничения которых допускают документ.

Поля `ACTIVE` и `ENABLED` выполняют разные функции: `ACTIVE` — активность настройки, `ENABLED` участвует в выборе кассы, которая может печатать чек.

## Пример

```php
namespace Local\Sale\Cashbox;

use Bitrix\Main\Application;
use Bitrix\Main\Loader;
use Bitrix\Sale\Cashbox\CheckManager;
use Bitrix\Sale\Cashbox\SellCheck;
use Bitrix\Sale\Order;
use Bitrix\Sale\Payment;

final class PaymentCheckService
{
    public static function createSellCheck(
        int $orderId,
        int $paymentId
    ): int
    {
        if (!Loader::includeModule('sale'))
        {
            throw new \RuntimeException('Не удалось подключить модуль sale');
        }

        $order = Order::load($orderId);
        if (!$order)
        {
            throw new \RuntimeException("Заказ {$orderId} не найден");
        }

        $payment = $order
            ->getPaymentCollection()
            ->getItemById($paymentId)
        ;

        if (!$payment)
        {
            throw new \RuntimeException(
                "Оплата {$paymentId} не найдена в заказе {$orderId}"
            );
        }

        if (!$payment->isPaid())
        {
            throw new \RuntimeException('Оплата еще не проведена');
        }

        $connection = Application::getConnection();
        $lockName = sprintf(
            'sale-check-%d-%d-%s',
            $orderId,
            $paymentId,
            SellCheck::getType()
        );

        if (!$connection->lock($lockName, 5))
        {
            throw new \RuntimeException(
                'Не удалось получить блокировку для создания чека'
            );
        }

        try
        {
            $checkId = self::findSellCheckId($payment);
            if ($checkId !== null)
            {
                return $checkId;
            }

            $result = CheckManager::addByType(
                [$payment],
                SellCheck::getType()
            );

            if (!$result->isSuccess())
            {
                throw new \RuntimeException(
                    implode('; ', $result->getErrorMessages())
                );
            }

            $checkId = self::findSellCheckId($payment);
            if ($checkId === null)
            {
                throw new \RuntimeException(
                    'Чек не создан: проверьте активные кассы и их ограничения'
                );
            }

            return $checkId;
        }
        finally
        {
            $connection->unlock($lockName);
        }
    }

    private static function findSellCheckId(Payment $payment): ?int
    {
        foreach (CheckManager::getCheckInfo($payment) as $id => $check)
        {
            if ($check['TYPE'] === SellCheck::getType())
            {
                return (int)$id;
            }
        }

        return null;
    }
}
```

Метод `addByType()` не всегда записывает идентификатор чека в `Result`. Если в системе нет активных касс, метод может вернуть успешный результат без новой записи, поэтому сервис повторно читает чеки оплаты.

Чек по отгрузке создается изменением `DEDUCTED` и сохранением заказа:

```php
$shipment->setField('DEDUCTED', 'Y');

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $saveResult->getErrorMessages())
    );
}

$checkInfo = CheckManager::getCheckInfo($shipment);
```

`Order::save()` не возвращает идентификаторы созданных чеков — читайте актуальный список после сохранения.

## Антипаттерны

### ❌ Вызов `addByType()` из `OnSalePaymentEntitySaved`
**Почему плохо:** событие срабатывает во время сохранения оплаты, а последующий `save()` может запустить стандартное создание чека — получится дубль.
**Как надо:** вызывать сервис после успешного `Order::save()` в точке интеграции.

### ❌ Зависимость от идентификатора в `Result` после `addByType()`
**Почему плохо:** идентификатор не всегда записывается, а без активных касс результат может быть успешным без записи.
**Как надо:** повторно читать чеки через `CheckManager::getCheckInfo()` и проверять наличие записи.

### ❌ Создание нового чека вместо `reprint()` после ошибки
**Почему плохо:** чек со статусом `N`, `P`, `Y` или `E` уже существует, новая запись создает вторую фискализацию.
**Как надо:** после устранения причины вызывать `CheckManager::reprint()`.

### ❌ Проверка строки типа из HTTP-запроса напрямую в `addByType()`
**Почему плохо:** произвольная строка может не соответствовать поддерживаемому классу чека.
**Как надо:** сопоставлять сценарий с известным классом или проверять строку по `CheckManager::getCheckTypeMap()`.

## Связанные разделы

- @docs/modules/sale/cashbox/overview.md — устройство подсистемы.
- @docs/modules/sale/cashbox/checks-read.md — чтение чеков и статусы.
- @docs/modules/sale/cashbox/checks-errors.md — ошибки печати и повтор.
