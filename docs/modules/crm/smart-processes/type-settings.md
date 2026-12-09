---
title: "Настройки типа смарт-процесса"
description: "Поля IS_..._ENABLED и методы фабрики is...Enabled: направления, стадии, клиент, товары, корзина, автоматизация, документы и дни до закрытия."
ai_summary: "Логические поля TypeTable управляют возможностями типа. Значение true включает возможность для всех элементов. Часть настроек добавляет поля, часть включает механизмы. setDaysBeforeClose задает срок до даты завершения."
tags: [bitrix, crm, smart-process, settings, capabilities]
---

# Настройки типа смарт-процесса

## Описание

Логические поля `TypeTable` вида `IS_..._ENABLED` управляют возможностями типа. Значение `true` включает возможность для всех элементов типа. Значение поля задает метод объекта `Type` вида `setIs...()`, например поле `IS_STAGES_ENABLED` — метод `setIsStagesEnabled(true)`. ORM-класс хранит значения в базе как `Y` и `N`, но в методы передавайте `bool`.

Часть настроек добавляет к элементам поля. Остальные настройки включают для типа другие возможности, например корзину или автоматизацию. Методы фабрики из таблицы возвращают `true`, если возможность включена.

## Границы

- Покрывает: поля `IS_..._ENABLED`, методы `setIs...()` и `is...Enabled()`, поле `DAYS_BEFORE_CLOSE` и `setDaysBeforeClose()`.
- Не покрывает: изменение настроек существующего типа и товарные позиции.
- Смежное — `@docs/modules/crm/smart-processes/update-type-settings.md`; `@docs/modules/crm/product-rows/product-rows-overview.md`.

## Параметры

| Поле типа | Метод фабрики | Что включает |
|---|---|---|
| `IS_CATEGORIES_ENABLED` | `isCategoriesEnabled()` | Несколько направлений. В интерфейсе настроек они называются воронками |
| `IS_STAGES_ENABLED` | `isStagesEnabled()` | Стадии и канбан |
| `IS_BEGIN_CLOSE_DATES_ENABLED` | `isBeginCloseDatesEnabled()` | Поля даты начала и даты завершения |
| `IS_CLIENT_ENABLED` | `isClientEnabled()` | Поле клиента с привязкой компании и контактов |
| `IS_LINK_WITH_PRODUCTS_ENABLED` | `isLinkWithProductsEnabled()` | Товарные позиции, сумму и валюту |
| `IS_MYCOMPANY_ENABLED` | `isMyCompanyEnabled()` | Поле реквизитов собственной компании |
| `IS_OBSERVERS_ENABLED` | `isObserversEnabled()` | Поле наблюдателей |
| `IS_SOURCE_ENABLED` | `isSourceEnabled()` | Поля источника и дополнительных сведений |
| `IS_RECURRING_ENABLED` | `isRecurringEnabled()` | Регулярные элементы, если функция доступна |
| `IS_RECYCLEBIN_ENABLED` | `isRecyclebinEnabled()` | Перенос удаленных элементов в корзину |
| `IS_AUTOMATION_ENABLED` | `isAutomationEnabled()` | Роботов и триггеры. Автоматизация включена, только если включены и стадии |
| `IS_BIZ_PROC_ENABLED` | `isBizProcEnabled()` | Дизайнер бизнес-процессов |
| `IS_DOCUMENTS_ENABLED` | `isDocumentGenerationEnabled()` | Печать документов через модуль `documentgenerator` |
| `IS_USE_IN_USERFIELD_ENABLED` | `isUseInUserfieldEnabled()` | Выбор элементов типа в пользовательском поле привязки к CRM |
| `IS_COUNTERS_ENABLED` | `isCountersEnabled()` | Счетчики |
| `IS_SET_OPEN_PERMISSIONS` | Нет | Максимальные права ролей на новые направления типа |

У нового объекта `Type` поле `IS_SET_OPEN_PERMISSIONS` по умолчанию равно `true`, а остальные поля из таблицы — `false`. Метод `setIsSetOpenPermissions(false)` отключает максимальные права для новых направлений.

Метод `setDaysBeforeClose()` задает поле `DAYS_BEFORE_CLOSE`: через сколько дней от текущей даты CRM назначает дату завершения нового элемента. Допустимы значения от 0 до 365. При значении `null` CRM назначает дату через семь дней.

## Пример

```php
$type->setIsStagesEnabled(true);
$type->setIsClientEnabled(true);
$type->setIsLinkWithProductsEnabled(true);
$type->setDaysBeforeClose(30);

$result = $type->save();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Передача `'Y'` или `'N'` в методы `setIs...()`
**Почему плохо:** методы ожидают `bool`, а строковые значения из базы приводят к неожиданному приведению типа.
**Как надо:** передавать `true` или `false`.

### ❌ Ожидание автоматизации без стадий
**Почему плохо:** фабрика считает автоматизацию включенной, только если включены и стадии, поэтому роботы не запустятся.
**Как надо:** включать `IS_STAGES_ENABLED` вместе с автоматизацией.

### ❌ Проверка возможностей по документации вместо фабрики
**Почему плохо:** состав полей и возможностей зависит от настроек конкретного типа.
**Как надо:** проверять `is...Enabled()` у фабрики типа.

## Чек-лист

- [ ] В `setIs...()` передается `bool`, а не `'Y'` или `'N'`?
- [ ] Автоматизация включается вместе с `IS_STAGES_ENABLED`?
- [ ] Возможности проверяются через `is...Enabled()` фабрики, а не по документации?
- [ ] `setDaysBeforeClose()` получает значение в диапазоне 0–365?
- [ ] `IS_SET_OPEN_PERMISSIONS` выставлен осознанно для новых направлений?

## Связанные разделы

- @docs/modules/crm/architecture/field-reference.md — поля, которые добавляют настройки.
- @docs/modules/crm/smart-processes/update-type-settings.md — изменение настроек.
- @docs/modules/crm/product-rows/product-rows-overview.md — товарные позиции.
