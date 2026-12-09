---
title: "Справочник: поля отгрузок ShipmentTable и ShipmentItemTable"
description: "Карта хранения отгрузок: служба доставки, стоимость, статусы, трекинг, списание, позиции отгрузки и резерв."
ai_summary: "ShipmentTable хранит отгрузки заказа: службу доставки, стоимость, статус, разрешение доставки, списание и трекинг. ShipmentItemTable связывает отгрузку с позициями корзины и хранит количество и резерв."
tags: [bitrix, sale, shipmenttable, delivery, database, fields, reference]
---

# Справочник: поля отгрузок ShipmentTable и ShipmentItemTable

## Описание

Класс `Bitrix\Sale\Internals\ShipmentTable` хранит отгрузки заказа. У одного заказа может быть несколько отгрузок. Обязательные поля отмечены `*`.

`Bitrix\Sale\Internals\ShipmentItemTable` связывает отгрузку с позициями корзины и хранит количество товара в конкретной отгрузке.

## Границы

- Покрывает: поля `ShipmentTable`, службу и стоимость доставки, статусы, трекинг, списание и `ShipmentItemTable`.
- Не покрывает: поля заказа и оплат.
- Смежное — `@docs/modules/sale/delivery/overview.md` и `@docs/modules/sale/delivery/shipment-state.md`.

## Параметры

Поля `ShipmentTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор отгрузки |
| `ORDER_ID`* | int | Идентификатор заказа |
| `ACCOUNT_NUMBER` | string(100) | Номер отгрузки для отображения и поиска |
| `DATE_INSERT` | datetime | Дата и время создания отгрузки |
| `DATE_UPDATE` | datetime | Дата последнего изменения |
| `STATUS_ID` | string(2) | Идентификатор статуса отгрузки |
| `DELIVERY_LOCATION` | string(50) | Код или идентификатор местоположения доставки |
| `DELIVERY_ID` | int | Идентификатор службы доставки |
| `DELIVERY_NAME` | string(255) | Название службы доставки, сохраненное в отгрузке |
| `BASE_PRICE_DELIVERY` | float | Базовая стоимость доставки до скидок и ручных изменений |
| `PRICE_DELIVERY` | float | Итоговая стоимость доставки |
| `CUSTOM_PRICE_DELIVERY` | bool | Ручная стоимость доставки: `Y`/`N`. По умолчанию `N` |
| `CURRENCY` | string(3) | Валюта стоимости доставки |
| `DISCOUNT_PRICE` | float | Сумма скидки на доставку |
| `WEIGHT` | float | Вес отгрузки. По умолчанию `0` |
| `ALLOW_DELIVERY` | bool | Доставка разрешена: `Y`/`N`. По умолчанию `N` |
| `DATE_ALLOW_DELIVERY` | datetime | Дата разрешения доставки |
| `EMP_ALLOW_DELIVERY_ID` | int | Пользователь, разрешивший доставку |
| `DEDUCTED` | bool | Товары списаны или отгружены: `Y`/`N`. По умолчанию `N` |
| `DATE_DEDUCTED` | datetime | Дата изменения флага `DEDUCTED` |
| `EMP_DEDUCTED_ID` | int | Пользователь, изменивший `DEDUCTED` |
| `REASON_UNDO_DEDUCTED` | string(255) | Причина отмены списания или отгрузки |
| `RESERVED` | bool | Товары отгрузки зарезервированы: `Y`/`N`. По умолчанию `N` |
| `DELIVERY_DOC_NUM` | string(20) | Номер документа доставки |
| `DELIVERY_DOC_DATE` | datetime | Дата документа доставки |
| `TRACKING_NUMBER` | string(255) | Трек-номер отправления |
| `TRACKING_STATUS` | int | Статус трекинга |
| `TRACKING_DESCRIPTION` | string(255) | Описание статуса трекинга |
| `TRACKING_LAST_CHECK` | datetime | Дата последней проверки трекинга |
| `TRACKING_LAST_CHANGE` | datetime | Дата последнего изменения трекинга |
| `PARAMS` | text | Сериализованные параметры отгрузки |
| `CANCELED` | bool | Отгрузка отменена: `Y`/`N`. По умолчанию `N` |
| `DATE_CANCELED` | datetime | Дата отмены отгрузки |
| `EMP_CANCELED_ID` | int | Пользователь, отменивший отгрузку |
| `REASON_CANCELED` | string(255) | Причина отмены |
| `MARKED` | bool | Проблема в отгрузке: `Y`/`N`. По умолчанию `N` |
| `DATE_MARKED` | datetime | Дата установки `MARKED` |
| `EMP_MARKED_ID` | int | Пользователь, установивший `MARKED` |
| `REASON_MARKED` | string(255) | Причина пометки отгрузки проблемной |
| `SYSTEM` | bool | Системная отгрузка: `Y`/`N`. По умолчанию `N` |
| `RESPONSIBLE_ID` | int | Ответственный пользователь |
| `COMMENTS` | string | Комментарий к отгрузке |
| `COMPANY_ID` | int | Компания, связанная с отгрузкой |
| `UPDATED_1C` | bool | Отгрузка обновлена из 1С: `Y`/`N` |
| `XML_ID` | string(255) | Внешний идентификатор отгрузки |
| `ID_1C` | string | Идентификатор отгрузки в 1С |
| `VERSION_1C` | string | Версия данных отгрузки из обмена с 1С |
| `EXTERNAL_DELIVERY` | bool | Доставка внешняя: `Y`/`N` |

Поля `ShipmentItemTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор позиции отгрузки |
| `ORDER_DELIVERY_ID`* | int | Идентификатор отгрузки из `ShipmentTable` |
| `BASKET_ID`* | int | Идентификатор позиции корзины из `BasketTable` |
| `DATE_INSERT` | datetime | Дата и время создания позиции отгрузки |
| `QUANTITY`* | float | Количество позиции корзины, которое входит в отгрузку |
| `RESERVED_QUANTITY`* | float | Зарезервированное количество по позиции отгрузки |
| `XML_ID` | string | Внешний идентификатор позиции отгрузки |

## Пример

```php
$shipments = \Bitrix\Sale\Internals\ShipmentTable::getList([
    'select' => [
        'ID',
        'ORDER_ID',
        'DELIVERY_ID',
        'SYSTEM',
        'ALLOW_DELIVERY',
        'DEDUCTED',
        'PRICE_DELIVERY',
        'CURRENCY',
        'TRACKING_NUMBER',
    ],
    'filter' => ['=ORDER_ID' => $orderId],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Запись `DEDUCTED = 'Y'` через ORM
**Почему плохо:** не обновляются служебные поля, события, резервы и связанные документы.
**Как надо:** менять поле через объект `Shipment` и сохранять заказ.

### ❌ Включение системной отгрузки в отчет по доставкам покупателю
**Почему плохо:** системная отгрузка содержит нераспределенные позиции и не представляет выбранную доставку.
**Как надо:** фильтровать по `SYSTEM = 'N'`.

## Чек-лист

- [ ] `DEDUCTED` меняется через объект `Shipment`, а не через ORM?
- [ ] Системная отгрузка (`SYSTEM = 'Y'`) исключена из отчета по доставкам?
- [ ] `ShipmentItemTable` связан с `BasketTable` по `BASKET_ID`?
- [ ] Стоимость доставки и скидка берутся из `ShipmentTable`?
- [ ] Трекинг хранится на уровне отгрузки, а не заказа?

## Связанные разделы

- @docs/modules/sale/delivery/overview.md — работа с доставкой.
- @docs/modules/sale/delivery/shipment-state.md — разрешение доставки и списание.
- @docs/modules/sale/reference/order-fields.md — поля заказа.
