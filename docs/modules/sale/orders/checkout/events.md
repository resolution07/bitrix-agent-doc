---
title: "События компонента оформления заказа"
description: "События OnSaleComponentOrder*, их параметры, флаги RECREATE_ORDER и CALCULATE_PAYMENT, примеры добавления данных и выбора оплаты."
ai_summary: "События компонента позволяют изменить входные данные, свойства, собранный заказ, результат для шаблона и AJAX-ответ. Обработчики регистрируют через addEventHandlerCompatible(). Пересборку и пересчет оплат запрашивают флагами в arUserResult."
tags: [bitrix, sale, checkout, events, component, ajax]
---

# События компонента оформления заказа

## Описание

События позволяют изменить стандартное поведение оформления. Когда компонент доходит до определенного этапа, событие передает обработчику данные для проверки или дополнения.

Используйте события компонента, если логика относится именно к публичному оформлению. Для общих правил заказа, которые должны работать в административном разделе и фоновых задачах, используйте события объектной модели `sale`.

## Границы

- Покрывает: события `OnSaleComponentOrder*`, их параметры, `addEventHandlerCompatible()`, флаги `RECREATE_ORDER` и `CALCULATE_PAYMENT`, изменение `JS_DATA` и AJAX-ответа.
- Не покрывает: события объектной модели `sale`, подтверждение и оплату заказа.
- События объектной модели — `@docs/modules/sale/orders/events.md`; подтверждение — `@docs/modules/sale/orders/checkout/confirm-and-pay.md`.

## Как выбрать

- Логика только для публичного оформления — событие компонента; правило для всех сценариев — событие объектной модели.
- Изменились данные нескольких частей заказа — `RECREATE_ORDER = 'Y'`; изменился только выбор оплаты — `CALCULATE_PAYMENT = 'Y'`.

## Параметры

| Событие | Момент вызова | Сценарий |
|---|---|---|
| `OnSaleComponentOrderUserResult` | После чтения данных формы, до создания заказа | Нормализовать или дополнить входные данные |
| `OnSaleComponentOrderProperties` | После подготовки значений свойств, до записи в коллекцию | Изменить значения свойств из формы |
| `OnSaleComponentOrderCreated` | После сборки и основного пересчета, до сохранения | Изменить заказ или зависимые данные и запросить пересчет |
| `OnSaleComponentOrderDeliveriesCalculated` | После расчета вариантов доставки | Дополнить или отфильтровать данные доставки |
| `OnSaleComponentOrderResultPrepared` | После подготовки результата для шаблона | Добавить или изменить данные результата |
| `OnSaleComponentOrderJsData` | После подготовки данных для JavaScript | Изменить `JS_DATA` перед передачей в клиент |
| `OnSaleComponentOrderShowAjaxAnswer` | Перед отправкой AJAX-ответа | Дополнить итоговый JSON |
| `OnSaleComponentOrderOneStepComplete` | После попытки сохранить заказ | Действие, которому нужен идентификатор созданного заказа |

В новых проектах используйте `OnSaleComponentOrderCreated` и `OnSaleComponentOrderResultPrepared`. События `OnSaleComponentOrderOneStep*` относятся к старому совместимому механизму.

Регистрируйте обработчики через `EventManager::addEventHandlerCompatible()`, чтобы получить аргументы и изменить переданные по ссылке массивы. Размещайте регистрацию в `/local/php_interface/init.php` или в подключаемом файле. Не регистрируйте обработчик в шаблоне компонента или внутри другого обработчика.

Основные параметры: `$arUserResult` — нормализованный выбор покупателя, `$arParams` — параметры компонента, `$arResult` — результат для шаблона, `$arDeliveryServiceAll` и `$arPaySystemServiceAll` — доступные сервисы, `$result` — массив AJAX-ответа.

Флаги пересчета в `OnSaleComponentOrderCreated`:

| Флаг | Когда использовать | Действие компонента |
|---|---|---|
| `RECREATE_ORDER = 'Y'` | Изменились данные, от которых зависят несколько частей заказа | Компонент полностью повторяет сборку заказа |
| `CALCULATE_PAYMENT = 'Y'` | Изменился выбор платежной системы или данные только для оплат | Повторный расчет коллекции оплат |

## Пример

Добавление данных в результат компонента:

```php
use Bitrix\Main\EventManager;
use Bitrix\Main\HttpRequest;
use Bitrix\Sale\Order;

EventManager::getInstance()->addEventHandlerCompatible(
    'sale',
    'OnSaleComponentOrderResultPrepared',
    static function (
        Order $order,
        array &$arUserResult,
        HttpRequest $request,
        array &$arParams,
        array &$arResult
    ): void
    {
        $arResult['CUSTOM_CHECKOUT_DATA'] = [
            'ORDER_PRICE' => $order->getPrice(),
            'PERSON_TYPE_ID' => $order->getPersonTypeId(),
        ];
    }
);
```

Выбор платежной системы по сумме заказа:

```php
EventManager::getInstance()->addEventHandlerCompatible(
    'sale',
    'OnSaleComponentOrderCreated',
    static function (
        Order $order,
        array &$arUserResult,
        HttpRequest $request,
        array &$arParams,
        array &$arResult,
        array &$arDeliveryServiceAll,
        array &$arPaySystemServiceAll
    ) use ($preferredPaySystemId, $minimumOrderPrice): void
    {
        if (
            $order->getPrice() >= $minimumOrderPrice
            && isset($arPaySystemServiceAll[$preferredPaySystemId])
        )
        {
            $arUserResult['PAY_SYSTEM_ID'] = $preferredPaySystemId;
            $arUserResult['CALCULATE_PAYMENT'] = 'Y';
        }
    }
);
```

## Антипаттерны

### ❌ Вызов `Order::save()` внутри события компонента
**Почему плохо:** штатный сценарий сохранит заказ после подтверждения и всех проверок; ручной вызов создает дубли и рекурсию.
**Как надо:** менять объект и запрашивать пересборку флагами.

### ❌ Повторная регистрация обработчика в шаблоне
**Почему плохо:** обработчик подключится несколько раз и выполнит действие многократно.
**Как надо:** регистрировать в `init.php` на каждом запросе.

### ❌ Действие в `OnSaleComponentOrderOneStepComplete` без проверки `$orderId`
**Почему плохо:** при ошибке сохранения идентификатор может быть пустым.
**Как надо:** проверять `$orderId` и результат сохранения перед внешним действием.

## Исключения и legacy

- События `OnSaleComponentOrderOneStep*` — старый совместимый механизм; в новых проектах используйте `OnSaleComponentOrderCreated` и `OnSaleComponentOrderResultPrepared`.

## Чек-лист

- [ ] Обработчик зарегистрирован через `addEventHandlerCompatible()` в `init.php`, а не в шаблоне?
- [ ] В событии компонента не вызывается `Order::save()`?
- [ ] Для изменения нескольких частей заказа выставляется `RECREATE_ORDER = 'Y'`?
- [ ] Для изменения только оплат выставляется `CALCULATE_PAYMENT = 'Y'`?
- [ ] В `OnSaleComponentOrderOneStepComplete` проверяется `$orderId`?

## Связанные разделы

- @docs/modules/sale/orders/checkout/overview.md — подключение компонента.
- @docs/modules/sale/orders/events.md — события объектной модели.
- @docs/modules/sale/orders/checkout/confirm-and-pay.md — подтверждение и оплата.
