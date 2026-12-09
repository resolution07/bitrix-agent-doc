---
title: "Поля смарт-процесса"
description: "Обязательный набор полей динамического типа и группы полей, которые добавляют настройки: даты, стадии, клиент, наблюдатели, товары и активность."
ai_summary: "Смарт-процесс всегда содержит ID, TITLE, XML_ID, поля создания и изменения, ответственного, OPENED, WEBFORM_ID, LAST_COMMUNICATION_TIME и CATEGORY_ID. Остальные группы зависят от настроек типа."
tags: [bitrix, crm, smart-process, fields, dynamic]
---

# Поля смарт-процесса

## Описание

Смарт-процесс всегда содержит `ID`, `TITLE`, `XML_ID`, поля создания и изменения, ответственного, `OPENED`, `WEBFORM_ID`, `LAST_COMMUNICATION_TIME` и `CATEGORY_ID`. Остальные группы зависят от настроек типа и доступности функций.

Публичный набор может также содержать поля родительских связей вида `PARENT_ID_*` и пользовательские поля. При включенном учете коммуникаций появляются `LAST_COMMUNICATION_CALL_TIME`, `LAST_COMMUNICATION_EMAIL_TIME`, `LAST_COMMUNICATION_IMOL_TIME` и `LAST_COMMUNICATION_WEBFORM_TIME`. Для коммерческого предложения фабрика добавляет `UTM_SOURCE`, `UTM_MEDIUM`, `UTM_CAMPAIGN`, `UTM_CONTENT` и `UTM_TERM`.

Перед чтением или записью проверяйте фактическую коллекцию выбранной фабрики. Статический список не заменяет `Factory::getFieldsCollection()`.

## Границы

- Покрывает: обязательный набор полей смарт-процесса и группы полей, которые добавляют настройки типа.
- Не покрывает: базовые поля фабричной модели и настройки типа, добавляющие поля.
- Смежное — `@docs/modules/crm/architecture/field-reference.md`: базовые поля; `@docs/modules/crm/smart-processes/type-settings.md`: настройки типа.

## Параметры

| Настройка типа | Какие поля добавляет |
|---|---|
| Начальная и конечная даты | `BEGINDATE`, `CLOSEDATE` |
| Стадии | `STAGE_ID`, `PREVIOUS_STAGE_ID`, `MOVED_BY`, `MOVED_TIME` |
| Клиент | `COMPANY_ID`, `CONTACT_ID`, `CONTACT_IDS`, `CONTACTS` |
| Наблюдатели | `OBSERVERS` |
| Источник | `SOURCE_ID`, `SOURCE_DESCRIPTION` |
| Товары | `CURRENCY_ID`, `ACCOUNT_CURRENCY_ID`, `IS_MANUAL_OPPORTUNITY`, `PRODUCT_ROWS`, `OPPORTUNITY`, `TAX_VALUE`, `OPPORTUNITY_ACCOUNT`, `TAX_VALUE_ACCOUNT` |
| Собственная компания | `MYCOMPANY_ID` |
| Последняя активность | `LAST_ACTIVITY_BY`, `LAST_ACTIVITY_TIME`, если поля есть в схеме |
| Повторение | `IS_RECURRING`, если повторение включено и доступно |

## Пример

Проверьте, какие поля фактически доступны у типа:

```php
$fieldsCollection = $factory->getFieldsCollection();

$hasProducts = $fieldsCollection->hasField(\Bitrix\Crm\Item::FIELD_NAME_PRODUCTS);
$hasObservers = $factory->isObserversEnabled();
$hasStages = $factory->isStagesEnabled();

if (!$hasProducts)
{
    throw new \RuntimeException('У типа нет товарных позиций');
}
```

## Антипаттерны

### ❌ Запись в поле выключенной возможности
**Почему плохо:** фабрика не включает такие поля в набор, поэтому значение не сохранится или операция вернет ошибку.
**Как надо:** проверять настройку типа методом фабрики и коллекцию полей до записи.

### ❌ Опора на статический список полей
**Почему плохо:** состав зависит от настроек и версии, поэтому список из документации может не совпасть со схемой.
**Как надо:** получать коллекцию через `getFieldsCollection()` конкретной фабрики.

## Чек-лист

- [ ] Состав полей получен через `getFieldsCollection()` конкретной фабрики?
- [ ] Возможность типа проверена методом фабрики до записи?
- [ ] Учтено, что поля `LAST_COMMUNICATION_*` появляются только при учете коммуникаций?
- [ ] Значение не пишется в поле выключенной возможности?

## Связанные разделы

- @docs/modules/crm/smart-processes/type-settings.md — настройки, добавляющие поля.
- @docs/modules/crm/architecture/field-reference.md — базовые поля модели.
- @docs/modules/crm/fields/item-fields.md — описания полей.
