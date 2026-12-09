---
title: "Полный сценарий создания заказа"
description: "Рабочий пример: корзина, тип плательщика, свойства, отгрузка, оплата, двойная проверка ограничений, doFinalAction и save."
ai_summary: "Пример создает заказ из несохраненной корзины: назначает тип плательщика, заполняет свойства, создает одну отгрузку и одну оплату, дважды проверяет ограничения и сохраняет заказ. Идентификаторы заменяют значениями проекта."
tags: [bitrix, sale, order, create, example, restrictions, save]
---

# Полный сценарий создания заказа

## Описание

Пример создает заказ из несохраненной корзины указанного пользователя. Он назначает тип плательщика, заполняет свойства, создает одну отгрузку и одну оплату, выполняет расчеты и сохраняет заказ.

Значения идентификаторов, коды свойств и данные покупателя замените на данные собственного проекта. Пример допускает, что `$deliveryId` и `$paySystemId` поступили из запроса, поэтому проверяет их по ограничениям собранного заказа до сохранения.

Константа `RestrictionManager::MODE_CLIENT` включает режим проверки для выбора покупателя: списки содержат только службы и платежные системы, доступные для текущей отгрузки или оплаты без ограничений.

## Границы

- Покрывает: полный пример от корзины до `save()`, тип плательщика, свойства, отгрузку, оплату, двойную проверку ограничений, `doFinalAction(true)`, предупреждения.
- Не покрывает: варианты без оплаты или отгрузки, идемпотентность и проверки состава корзины.
- Заказ без коллекций — `@docs/modules/sale/orders/create/optional-collections.md`; проверки — `@docs/modules/sale/orders/create/edge-cases.md`.

## Как выбрать

- Условия заказа не изменились — сохраняйте; выбранный сервис стал недоступен — возвращайте список вариантов вызывающему коду.

## Параметры

- `$ensureSuccess` — вспомогательная функция проверки `Result`.
- `$propertyValues` — значения свойств по символьным кодам.
- Двойная проверка ограничений: до расчета, чтобы не допустить недоступные сервисы, и после `doFinalAction(true)`, чтобы учесть итоговую сумму.

## Пример

```php
use Bitrix\Main\Loader;
use Bitrix\Main\Result;
use Bitrix\Sale\Basket;
use Bitrix\Sale\Delivery\Services\Manager as DeliveryManager;
use Bitrix\Sale\Fuser;
use Bitrix\Sale\Order;
use Bitrix\Sale\PaySystem\Manager as PaySystemManager;
use Bitrix\Sale\Services\Base\RestrictionManager;

if (!Loader::includeModule('sale'))
{
    throw new \RuntimeException('Не удалось подключить модуль sale');
}

// Подготовка входных данных
$siteId = 's1';
$userId = 123;
$personTypeId = 1;
$deliveryId = 2;
$paySystemId = 3;

$propertyValues = [
    'FIO' => 'Иван Петров',
    'EMAIL' => 'buyer@example.ru',
    'PHONE' => '+7 900 000-00-00',
    'LOCATION' => '0000073738',
    'ADDRESS' => 'ул. Примерная, д. 1',
];

$ensureSuccess = static function (Result $result, string $operation): void
{
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(
            $operation . ': ' . implode('; ', $result->getErrorMessages())
        );
    }
};

// Получение и пересчет корзины
$fuserId = Fuser::getIdByUserId($userId);
if ($fuserId === false)
{
    throw new \RuntimeException('Не удалось получить FUSER для пользователя');
}

$basket = Basket::loadItemsForFUser($fuserId, $siteId);

$ensureSuccess($basket->refresh(), 'Не удалось пересчитать корзину');
$ensureSuccess($basket->save(), 'Не удалось сохранить пересчитанную корзину');

$orderableBasket = $basket->getOrderableItems();
if ($orderableBasket->isEmpty())
{
    throw new \RuntimeException('В корзине нет доступных для заказа позиций');
}

// Создание заказа и заполнение свойств
$order = Order::create($siteId, $userId);

$ensureSuccess(
    $order->setPersonTypeId($personTypeId),
    'Не удалось назначить тип плательщика'
);

$ensureSuccess(
    $order->setBasket($orderableBasket),
    'Не удалось передать корзину в заказ'
);

$propertyCollection = $order->getPropertyCollection();
foreach ($propertyValues as $propertyCode => $propertyValue)
{
    $property = $propertyCollection->getItemByOrderPropertyCode($propertyCode);
    if (!$property)
    {
        throw new \RuntimeException(
            "Свойство заказа с кодом {$propertyCode} не найдено"
        );
    }

    $ensureSuccess(
        $property->setValue($propertyValue),
        "Не удалось заполнить свойство {$propertyCode}"
    );
}

// Создание отгрузки и выбор службы доставки
$shipmentCollection = $order->getShipmentCollection();
$shipment = $shipmentCollection->createItem();
$shipmentItemCollection = $shipment->getShipmentItemCollection();

foreach ($order->getBasket() as $basketItem)
{
    $shipmentItem = $shipmentItemCollection->createItem($basketItem);
    if (!$shipmentItem)
    {
        throw new \RuntimeException('Не удалось создать позицию отгрузки');
    }

    $ensureSuccess(
        $shipmentItem->setQuantity($basketItem->getQuantity()),
        'Не удалось установить количество в отгрузке'
    );
}

$availableDeliveries = DeliveryManager::getRestrictedObjectsList($shipment);
$delivery = $availableDeliveries[$deliveryId] ?? null;
if (!$delivery)
{
    throw new \RuntimeException('Служба доставки недоступна для заказа');
}

$shipment->setDeliveryService($delivery);

$ensureSuccess(
    $shipmentCollection->calculateDelivery(),
    'Не удалось рассчитать доставку'
);

// Создание оплаты и выбор платежной системы
$payment = $order->getPaymentCollection()->createItem();

$ensureSuccess(
    $payment->setField('SUM', $order->getPrice()),
    'Не удалось установить предварительную сумму оплаты'
);

$availablePaySystems = PaySystemManager::getListWithRestrictions(
    $payment,
    RestrictionManager::MODE_CLIENT
);

if (!isset($availablePaySystems[$paySystemId]))
{
    throw new \RuntimeException('Платежная система недоступна для заказа');
}

$paySystem = PaySystemManager::getObjectById($paySystemId);
if (!$paySystem)
{
    throw new \RuntimeException('Платежная система не найдена');
}

$payment->setPaySystemService($paySystem);

// Финальный расчет и повторная проверка ограничений
$ensureSuccess(
    $order->doFinalAction(true),
    'Не удалось выполнить финальный расчет заказа'
);

$ensureSuccess(
    $payment->setField('SUM', $order->getPrice()),
    'Не удалось установить сумму оплаты'
);

$availableDeliveries = DeliveryManager::getRestrictedObjectsList($shipment);
if (!isset($availableDeliveries[$deliveryId]))
{
    throw new \RuntimeException(
        'После финального расчета служба доставки стала недоступна'
    );
}

$availablePaySystems = PaySystemManager::getListWithRestrictions(
    $payment,
    RestrictionManager::MODE_CLIENT
);

if (!isset($availablePaySystems[$paySystemId]))
{
    throw new \RuntimeException(
        'После финального расчета платежная система стала недоступна'
    );
}

// Сохранение заказа
$saveResult = $order->save();
$ensureSuccess($saveResult, 'Не удалось сохранить заказ');

$saveWarnings = $saveResult->getWarningMessages();
$orderId = (int)$saveResult->getId();
```

Верните доступные варианты вызывающему коду, если условия заказа изменились. Не сохраняйте прежний выбор автоматически. Обязательные свойства зависят от типа плательщика: добавьте их в `$propertyValues`, иначе `Order::save()` вернет ошибку проверки данных или сохранит заказ с предупреждениями.

## Антипаттерны

### ❌ Одна проверка ограничений — до финального расчета
**Почему плохо:** после применения скидок и налогов сумма и состав заказа меняются, и выбранный сервис может стать недоступным.
**Как надо:** проверять ограничения повторно после `doFinalAction(true)`.

### ❌ Игнорирование `$saveWarnings`
**Почему плохо:** успешный `isSuccess()` не означает, что предупреждений нет; внешний процесс получит неподтвержденное состояние.
**Как надо:** сохранять предупреждения и не запускать оплату автоматически, если они блокирующие.

## Чек-лист

- [ ] Ограничения доставки и оплаты проверены до расчета и повторно после `doFinalAction(true)`?
- [ ] Сумма оплаты записывается после финального расчета?
- [ ] Корзина пересчитана через `refresh()` и содержит доступные позиции?
- [ ] Свойства заполняются после `setPersonTypeId()`?
- [ ] Предупреждения `getWarningMessages()` сохраняются и обрабатываются?

## Связанные разделы

- @docs/modules/sale/orders/create/build-order.md — шаги создания заказа.
- @docs/modules/sale/orders/create/edge-cases.md — варианты серверного сценария.
- @docs/modules/sale/orders/create/optional-collections.md — заказ без оплаты или отгрузки.
