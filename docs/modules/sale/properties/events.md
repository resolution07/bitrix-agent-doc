---
title: "События значения свойства заказа"
description: "События OnBefore/OnSalePropertyValueSetField, EntitySaved и Deleted: момент вызова, параметры и нормализация значения."
ai_summary: "OnBeforeSalePropertyValueSetField позволяет вернуть новое значение через EventResult с ключом VALUE и не вызывает событие повторно. NAME равен VALUE при изменении значения. События EntitySaved и Deleted сообщают о попытке операции, а не о записи в базу."
tags: [bitrix, sale, properties, events, eventresult, validation]
---

# События значения свойства заказа

## Описание

Событие выбирайте по моменту, когда должна выполниться логика. `OnBeforeSalePropertyValueSetField` вызывается при попытке изменить поле, до изменения — используйте его, если значение нужно нормализовать или отклонить во всех местах, которые меняют объект. `OnSalePropertyValueSetField` вызывается при изменении поля, перед присваиванием значения, и позволяет сравнить новое и прежнее значения.

`OnSalePropertyValueEntitySaved` вызывается при попытке записать значение во время `Order::save()`, `OnSalePropertyValueDeleted` — при попытке удалить значение во время сохранения заказа.

Параметр `ENTITY` содержит объект `Bitrix\Sale\PropertyValue`. Если меняется значение свойства, параметр `NAME` равен `VALUE`. Параметр `VALUES` содержит прежние значения изменённых полей либо поля удаляемого значения.

События изменения объекта в памяти не означают, что данные записаны в базу. Надежный результат дает `Order::save()` с последующей проверкой сохраненного состояния.

## Границы

- Покрывает: `OnBeforeSalePropertyValueSetField`, `OnSalePropertyValueSetField`, `OnSalePropertyValueEntitySaved`, `OnSalePropertyValueDeleted`, параметры и нормализацию значения.
- Не покрывает: очистку значений и события заказа.
- Смежное — `@docs/modules/sale/properties/edit.md` и `@docs/modules/sale/orders/events.md`.

## Как выбрать

- Нужна нормализация до изменения — `OnBeforeSalePropertyValueSetField` с `EventResult`.
- Нужно сравнить новое и прежнее значение — `OnSalePropertyValueSetField`.
- Нужно изменить значение при сохранении — `OnSaleOrderBeforeSaved`.

## Параметры

- `OnBeforeSalePropertyValueSetField` — `ENTITY`, `NAME`, `VALUE`; обработчик возвращает новое значение в `EventResult`.
- `OnSalePropertyValueSetField` — `ENTITY`, `NAME`, `VALUE`, `OLD_VALUE`.
- `OnSalePropertyValueEntitySaved` — `ENTITY`, `VALUES`; сообщает о попытке записи.
- `OnSalePropertyValueDeleted` — `VALUES`; вызывается только при удалении значения, не настройки.

## Пример

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventManager;
use Bitrix\Main\EventResult;
use Bitrix\Sale\PropertyValue;

EventManager::getInstance()->addEventHandler(
    'sale',
    'OnBeforeSalePropertyValueSetField',
    static function (Event $event)
    {
        $propertyValue = $event->getParameter('ENTITY');
        $fieldName = $event->getParameter('NAME');
        $value = $event->getParameter('VALUE');

        if (
            !$propertyValue instanceof PropertyValue
            || $fieldName !== 'VALUE'
            || $propertyValue->getField('CODE') !== 'LOYALTY_NUMBER'
        )
        {
            return;
        }

        $normalizedValue = strtoupper(trim((string)$value));

        $event->addResult(
            new EventResult(
                EventResult::SUCCESS,
                ['VALUE' => $normalizedValue]
            )
        );
    }
);
```

Проверяйте `NAME` и код свойства в начале обработчика: событие вызывается для каждого изменяемого значения свойства, а не только для одного кода.

Если нужно изменить значение во время сохранения заказа, используйте `OnSaleOrderBeforeSaved` — см. раздел о событиях заказа.

## Антипаттерны

### ❌ Вызов `setValue()` для того же объекта внутри `OnBeforeSalePropertyValueSetField`
**Почему плохо:** повторный вызов запускает то же событие и создает рекурсию.
**Как надо:** возвращать массив с ключом `VALUE` через `EventResult`.

### ❌ Обработчик без проверки `NAME`
**Почему плохо:** событие приходит для всех изменяемых полей значения, и логика применится к служебным полям.
**Как надо:** проверять `$fieldName === 'VALUE'` и код свойства.

### ❌ Считать `OnSalePropertyValueEntitySaved` подтверждением записи
**Почему плохо:** событие сообщает о попытке операции, а не об успехе сохранения.
**Как надо:** проверять результат `Order::save()` и перезагружать заказ при необходимости.

### ❌ Использование `OnSalePropertyValueDeleted` для очистки пустым значением
**Почему плохо:** пустое значение не вызывает это событие, обработчик не сработает.
**Как надо:** для удаления вызывать `PropertyValue::delete()` и сохранять заказ.

## Чек-лист

- [ ] Обработчик проверяет `NAME` и код свойства?
- [ ] Нормализация возвращается через `EventResult` с ключом `VALUE`?
- [ ] Внутри обработчика не вызывается `setValue()` для того же объекта?
- [ ] `OnSalePropertyValueEntitySaved` не считается подтверждением записи?
- [ ] Для удаления используется `delete()`, а не пустое значение?

## Связанные разделы

- @docs/modules/sale/properties/edit.md — изменение, очистка и удаление значения.
- @docs/modules/sale/orders/events.md — события заказа и связанных объектов.
- @docs/modules/sale/orders/notifications-reliability.md — защита от повторных срабатываний.
