---
title: "Справочник: поля оплат PaymentTable и PayableItemTable"
description: "Карта хранения оплат заказа: сумма, платежная система, статусы, возврат, служебные данные сервиса и привязка к позициям."
ai_summary: "PaymentTable хранит оплаты заказа, у которого их может быть несколько. PayableItemTable связывает оплату с позицией корзины или отгрузкой. Для изменения используют PaymentCollection, для чтения — эти таблицы."
tags: [bitrix, sale, paymenttable, payableitem, database, fields, reference]
---

# Справочник: поля оплат PaymentTable и PayableItemTable

## Описание

Класс `Bitrix\Sale\Internals\PaymentTable` хранит оплаты заказа. У одного заказа может быть несколько оплат. Обязательные поля отмечены `*`.

`Bitrix\Sale\Internals\PayableItemTable` связывает оплату с оплачиваемой позицией корзины или отгрузкой.

## Границы

- Покрывает: поля `PaymentTable`, статусы сервиса, признаки возврата и поля `PayableItemTable`.
- Не покрывает: поля заказа и отгрузок.
- Смежное — `@docs/modules/sale/payments/overview.md` и `@docs/modules/sale/payments/refunds.md`.

## Параметры

Поля `PaymentTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор оплаты |
| `ORDER_ID`* | int | Идентификатор заказа |
| `ACCOUNT_NUMBER` | string(100) | Номер оплаты для отображения и поиска |
| `PAID` | bool | Оплата проведена: `Y`/`N`. По умолчанию `N` |
| `DATE_PAID` | datetime | Дата и время оплаты |
| `EMP_PAID_ID` | int | Пользователь, установивший оплату |
| `PAY_SYSTEM_ID`* | int | Идентификатор платежной системы |
| `PAY_SYSTEM_NAME`* | string(128) | Название платежной системы, сохраненное в оплате |
| `SUM`* | float | Сумма оплаты. По умолчанию `0.0000` |
| `CURRENCY`* | string(3) | Валюта оплаты |
| `PRICE_COD` | float | Сумма наложенного платежа |
| `PS_STATUS` | bool | Платежная система вернула успешный статус: `Y`/`N` |
| `PS_STATUS_CODE` | string(255) | Код статуса от платежной системы |
| `PS_INVOICE_ID` | string | Идентификатор счета или платежа во внешней системе |
| `PS_STATUS_DESCRIPTION` | string(512) | Описание статуса платежной системы |
| `PS_STATUS_MESSAGE` | string(250) | Сообщение платежной системы |
| `PS_SUM` | float | Сумма, которую вернула платежная система |
| `PS_CURRENCY` | string(3) | Валюта, которую вернула платежная система |
| `PS_RESPONSE_DATE` | datetime | Дата и время ответа платежной системы |
| `PS_RECURRING_TOKEN` | string(255) | Токен рекуррентного платежа |
| `PS_CARD_NUMBER` | string(64) | Маскированный номер карты или иной идентификатор средства |
| `PAY_VOUCHER_NUM` | string(20) | Номер платежного документа |
| `PAY_VOUCHER_DATE` | date | Дата платежного документа |
| `DATE_PAY_BEFORE` | date | Дата, до которой нужно выполнить оплату |
| `DATE_BILL` | datetime | Дата выставления счета |
| `XML_ID` | string(255) | Внешний идентификатор оплаты |
| `RESPONSIBLE_ID` | int | Ответственный пользователь |
| `EMP_RESPONSIBLE_ID` | int | Пользователь, назначивший ответственного |
| `DATE_RESPONSIBLE_ID` | datetime | Дата назначения ответственного |
| `COMMENTS` | string | Комментарий к оплате |
| `COMPANY_ID` | int | Компания, связанная с оплатой |
| `PAY_RETURN_NUM` | string(20) | Номер документа возврата |
| `PAY_RETURN_DATE` | date | Дата документа возврата |
| `EMP_RETURN_ID` | int | Пользователь, оформивший возврат |
| `PAY_RETURN_COMMENT` | string | Комментарий к возврату |
| `IS_RETURN` | enum | Состояние возврата: `N` — нет, `Y` — выполнен, `P` — частичный. По умолчанию `N` |
| `MARKED` | bool | Проблема в оплате: `Y`/`N`. По умолчанию `N` |
| `DATE_MARKED` | datetime | Дата установки `MARKED` |
| `EMP_MARKED_ID` | int | Пользователь, установивший `MARKED` |
| `REASON_MARKED` | string(255) | Причина пометки оплаты проблемной |
| `UPDATED_1C` | bool | Оплата обновлена из 1С: `Y`/`N` |
| `ID_1C` | string | Идентификатор оплаты в 1С |
| `VERSION_1C` | string | Версия данных оплаты из обмена с 1С |
| `EXTERNAL_PAYMENT` | enum | Внешняя оплата: `N` — нет, `Y` — да, `F` — отдельный режим |

Поля `PayableItemTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор записи привязки |
| `PAYMENT_ID`* | int | Идентификатор оплаты из `PaymentTable` |
| `ENTITY_ID`* | int | Идентификатор оплачиваемого объекта; смысл зависит от `ENTITY_TYPE` |
| `ENTITY_TYPE`* | enum | `BASKET_ITEM` — позиция корзины, `SHIPMENT` — отгрузка |
| `DATE_INSERT` | datetime | Дата и время создания привязки |
| `QUANTITY`* | float | Количество оплачиваемого товара или услуги |
| `XML_ID` | string | Внешний идентификатор записи привязки |

## Пример

```php
$payments = \Bitrix\Sale\Internals\PaymentTable::getList([
    'select' => ['ID', 'ORDER_ID', 'PAID', 'SUM', 'CURRENCY', 'PAY_SYSTEM_ID', 'IS_RETURN'],
    'filter' => ['=ORDER_ID' => $orderId],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Изменение `PAID` или `SUM` через `PaymentTable::update()`
**Почему плохо:** не обновляются суммы заказа, события оплаты и кассовые документы.
**Как надо:** менять оплату через `Payment::setField()` или `Payment::setPaid()` и сохранять заказ.

### ❌ Связывание оплаты с позицией без учета количества
**Почему плохо:** количество в привязке не должно превышать количество позиции в корзине; иначе распределение оплаты некорректно.
**Как надо:** проверять количество и использовать `PayableItemCollection` через объектную модель.

## Чек-лист

- [ ] `PAID` и `SUM` не меняются через `PaymentTable::update()`?
- [ ] Изменения выполняются через `Payment::setField()` или `setPaid()`?
- [ ] Привязка `PayableItemTable` создается через объектную модель?
- [ ] Количество в привязке не превышает количество позиции?
- [ ] `IS_RETURN` отражает реальное состояние возврата?

## Связанные разделы

- @docs/modules/sale/payments/overview.md — устройство оплат.
- @docs/modules/sale/payments/refunds.md — возвраты оплаты.
- @docs/modules/sale/reference/order-fields.md — поля заказа.
