---
title: "Пользовательские поля CRM"
description: "Создание пользовательского поля через CCrmFields, сброс кеша коллекции, запись значения через Item и ограничения обязательности и списков."
ai_summary: "Поле создают классическим API CCrmFields с ID объекта из getUserFieldEntityId(). Имя начинается с UF_CRM_. После создания сбрасывают кеш коллекции и записывают значение через Item. Обязательное поле без значений блокирует создание и смену стадии."
tags: [bitrix, crm, fields, userfields, crmfields]
---

# Пользовательские поля CRM

## Описание

Пользовательское поле нужно, когда интеграции требуется хранить значение, для которого у типа нет системного поля. Сначала создайте поле для типа элемента, затем записывайте значение через `Item` и операцию, как для системного поля.

Для создания поля CRM использует классический API. Класс `CCrmFields` создает пользовательское поле CRM и сбрасывает кеш менеджера пользовательских полей. Коллекцию полей, сохраненную в фабрике, этот метод не сбрасывает. Конструктор принимает менеджер пользовательских полей и ID объекта поля, который возвращает `Factory::getUserFieldEntityId()`, например `CRM_CONTACT` для контакта.

Метод `AddField($fields)` принимает массив параметров, как метод `CUserTypeEntity::Add()`, и возвращает `true` при успехе. Текст ошибки возвращает `$APPLICATION->GetException()`. Метод не проверяет права пользователя, поэтому запускайте создание поля в доверенном коде, например при установке или обновлении модуля. Ядро требует префикс `UF_`, а по соглашению CRM имя поля начинается с `UF_CRM_`.

## Границы

- Покрывает: создание поля через `CCrmFields`, `getUserFieldEntityId()`, `AddField()`, сброс кеша коллекции, запись значения через `Item`.
- Не покрывает: описания полей и их типы, подготовку значений к записи.
- Смежное — `@docs/modules/crm/fields/item-fields.md`: коллекция полей; `@docs/modules/crm/fields/prepare-values.md`: форматы значений.

## Параметры

- `getUserFieldEntityId()` — ID объекта поля;
- `AddField($fields)` — создание поля;
- `hasField($fieldName)` — проверка наличия;
- `clearFieldsCollectionCache()` — сброс коллекции фабрики;
- `set($fieldName, $value)` — запись значения.

## Пример

Создайте у контакта множественное строковое поле `UF_CRM_DOCUMENT_TYPES` для типов документов клиента.

```php
$fieldName = 'UF_CRM_DOCUMENT_TYPES';
if (!$contactFactory->getFieldsCollection()->hasField($fieldName))
{
    $crmFields = new \CCrmFields($GLOBALS['USER_FIELD_MANAGER'], $contactFactory->getUserFieldEntityId());
    $isAdded = $crmFields->AddField([
        'ENTITY_ID' => $contactFactory->getUserFieldEntityId(),
        'FIELD_NAME' => $fieldName,
        'USER_TYPE_ID' => 'string',
        'MULTIPLE' => 'Y',
        'MANDATORY' => 'N',
        'EDIT_FORM_LABEL' => ['ru' => 'Типы документов'],
        'LIST_COLUMN_LABEL' => ['ru' => 'Типы документов'],
    ]);

    if (!$isAdded)
    {
        $exception = $GLOBALS['APPLICATION']->GetException();
        throw new \RuntimeException($exception ? $exception->GetString() : 'Не удалось создать поле');
    }

    $contactFactory->clearFieldsCollectionCache();
}

$isFieldReady = $contactFactory->getFieldsCollection()->hasField($fieldName);
```

Запись значения выполняется как для системного поля:

```php
$contact->set('UF_CRM_DOCUMENT_TYPES', ['Договор', 'Акт']);

$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $contactFactory->getUpdateOperation($contact, $context)->launch();
```

## Антипаттерны

### ❌ Создание обязательного поля при пустых значениях
**Почему плохо:** пустое обязательное поле остановит создание элемента и смену стадии. Исключение — переход в стадию провала.
**Как надо:** сначала заполнить значения, затем включать обязательность.

### ❌ Запись значения в объект, загруженный до создания поля
**Почему плохо:** у такого объекта нет поля, и `set()` выбросит `ArgumentException`.
**Как надо:** читать контакт заново после создания поля, лучше в следующем запросе.

### ❌ Создание поля на каждом хите
**Почему плохо:** метод не проверяет существование и не проверяет права, а повторный вызов приведет к ошибке или лишней нагрузке.
**Как надо:** проверять `hasField()` и создавать поле в установщике модуля.

## Чек-лист

- [ ] Имя поля начинается с `UF_CRM_`?
- [ ] Перед созданием проверено `hasField()`?
- [ ] После создания вызван `clearFieldsCollectionCache()`?
- [ ] Поле создается в установщике, а не на каждом хите?
- [ ] Обязательность включается только после заполнения значений?

## Связанные разделы

- @docs/modules/crm/fields/item-fields.md — коллекция полей.
- @docs/modules/crm/fields/prepare-values.md — форматы значений.
- @docs/cms-basics/userfields/overview.md — параметры и типы пользовательских полей.
