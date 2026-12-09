---
title: "События касс и чеков"
description: "Точки расширения подсистемы касс: подготовка данных чека, регистрация обработчиков и типов, сопоставление документов и уведомление покупателя."
ai_summary: "OnSaleCheckPrepareData меняет массив данных чека в верхнем регистре, OnCheckCollateDocuments заменяет стандартное сопоставление документов. OnPrintableCheckSend уведомляет покупателя после фискализации и не отправляет чек в кассу."
tags: [bitrix, sale, cashbox, events, checks, notification]
---

# События касс и чеков

## Описание

События модуля `sale` изменяют подготовленные данные, регистрируют классы и расширяют жизненный цикл чека. Собственную схему сопоставления автоматических чеков задавайте через `OnCheckCollateDocuments`: обработчик получает документы, а модуль формирует чеки на их основе. Обработчик должен учитывать чеки, которые модуль уже создал, иначе одно изменение документов приведет к повторной фискализации.

Событие `OnPrintableCheckSend` не отправляет чек в кассу — оно только уведомляет покупателя после успешной фискализации.

## Границы

- Покрывает: `OnSaleCheckPrepareData`, `OnCheckCollateDocuments`, `OnGetCustomCashboxHandlers`, `OnGetCustomCheckList`, `OnPrintableCheckSend`, `OnCheckPrintError`.
- Не покрывает: регистрацию собственного обработчика кассы и повтор печати.
- Смежное — `@docs/modules/sale/cashbox/custom-handler.md`: регистрация обработчика кассы; `@docs/modules/sale/cashbox/checks-create.md`: создание чеков и сопоставление документов.

## Как выбрать

- Если нужно изменить данные чека — используйте `OnSaleCheckPrepareData`.
- Если нужно заменить стандартное сопоставление документов — `OnCheckCollateDocuments`.
- Если нужен новый тип чека — `OnGetCustomCheckList`.
- Если нужно уведомить покупателя после фискализации — `OnPrintableCheckSend`.

## Параметры

- `OnSaleCheckPrepareData` — после сборки данных чека: массив данных и тип чека; обработчик изменяет массив и возвращает его.
- `OnGetCustomCashboxHandlers` — при формировании списка обработчиков касс: класс => путь к файлу.
- `OnGetCustomCheckList` — при формировании списка типов чеков: класс пользовательского чека => путь к файлу.
- `onSaleCashboxRestrictionsClassNamesBuildList` — список классов ограничений касс.
- `OnCheckCollateDocuments` — до автоматического создания чеков: `ENTITIES`, результат с `TYPE`, `ENTITIES`, `RELATED_ENTITIES`.
- `OnBeforeCheckAddVerify` — после сопоставления, перед `addByType()`: `false` запрещает создание чека.
- `OnCheckValidationError` — после неуспешного `Check::validate()`, до сохранения чека.
- `OnPrintableCheckSend` — после успешного сохранения результата печати: `PAYMENT`, `SHIPMENT`, `CHECK`.
- `OnCheckPrintError` — после сохранения окончательной ошибки, параметры содержат структуру `ERROR`.

## Пример

Данные для кассы разделены на два формата. `Check::getDataForCheck()` возвращает массив с ключами в нижнем регистре: `type`, `calculated_sign`, `unique_id`, `currency`, `items`, `payments`, `total_sum`. Событие `OnSaleCheckPrepareData` работает с внутренним массивом в верхнем регистре: `ORDER`, `PAYMENTS`, `PRODUCTS`, `DELIVERY`, `BUYER`, `TOTAL_SUM`, `CURRENCY`; тип чека передается вторым аргументом.

Для способа расчета в элементах `PAYMENTS` используйте ключ `TYPE` со значениями `cash`, `cashless`, `advance` или `credit`.

Уведомление покупателя после печати:

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventManager;
use Bitrix\Main\EventResult;

$notificationSender = static function (
    $payment,
    $shipment,
    array $check
): bool
{
    // Замените на вызов собственного сервиса уведомлений
    return false;
};

EventManager::getInstance()->addEventHandler(
    'sale',
    'OnPrintableCheckSend',
    static function (Event $event) use ($notificationSender): EventResult
    {
        $payment = $event->getParameter('PAYMENT');
        $shipment = $event->getParameter('SHIPMENT');
        $check = $event->getParameter('CHECK');

        $notificationSent = $notificationSender(
            $payment,
            $shipment,
            $check
        );

        return new EventResult(
            $notificationSent
                ? EventResult::SUCCESS
                : EventResult::ERROR
        );
    }
);
```

Если хотя бы один обработчик вернул `EventResult::SUCCESS`, модуль фиксирует обработку уведомления и не запускает стандартную отправку. Если обработчику нужны актуальные `STATUS` и `LINK_PARAMS`, повторно получите чек через `CheckManager::getLastPrintableCheckInfo()`.

## Антипаттерны

### ❌ Поиск типа чека внутри массива `OnSaleCheckPrepareData`
**Почему плохо:** модуль передает тип отдельным аргументом, а внутренний массив не содержит этого ключа.
**Как надо:** читать тип из второго аргумента обработчика.

### ❌ Изменение заказа из `OnSaleCheckPrepareData`
**Почему плохо:** обработчик возвращает данные конкретного чека, а не новые значения оплаты, отгрузки или корзины.
**Как надо:** менять только массив данных чека.

### ❌ Успешный `EventResult` до подтверждения приема уведомления
**Почему плохо:** модуль считает уведомление обработанным и не запускает стандартную отправку, покупатель не получает сообщение.
**Как надо:** возвращать успех только после ответа собственного сервиса.

### ❌ Регистрация пустого класса чека ради нового названия
**Почему плохо:** пользовательский тип отвечает за фискальный признак и допустимые документы, а не только за подпись.
**Как надо:** использовать стандартный класс или `OnCheckCollateDocuments`, если они решают задачу.

## Чек-лист

- [ ] Тип чека читается из второго аргумента `OnSaleCheckPrepareData`, а не из внутреннего массива?
- [ ] Обработчик `OnSaleCheckPrepareData` меняет только данные чека и не трогает заказ?
- [ ] `OnCheckCollateDocuments` учитывает чеки, которые модуль уже создал?
- [ ] `EventResult::SUCCESS` в `OnPrintableCheckSend` возвращается только после ответа собственного сервиса?
- [ ] Для актуальных `STATUS` и `LINK_PARAMS` чек перечитывается через `getLastPrintableCheckInfo()`?

## Связанные разделы

- @docs/modules/sale/cashbox/custom-handler.md — регистрация обработчика кассы.
- @docs/modules/sale/cashbox/checks-create.md — создание чеков и сопоставление документов.
- @docs/modules/sale/orders/events.md — общий механизм событий модуля.
