---
title: "Пользовательские поля через API"
description: "Создание, обновление и удаление полей методами CUserTypeEntity, значения через CUserTypeManager и CUserFieldEnum, выборка в ORM и поля для любого объекта."
ai_summary: "Описания полей читают через \\Bitrix\\Main\\UserFieldTable, создают и меняют через CUserTypeEntity (Add, Update, Delete). Значения обновляют CUserTypeManager::Update, варианты списка — CUserFieldEnum::SetEnumValues. Для ORM в класс таблицы добавляют getUfId(), после чего поля доступны в select, where и order."
tags: [bitrix, userfields, cusertypeentity, usertypemanager, orm]
---

# Пользовательские поля через API

## Описание

Чтобы прочитать описания полей, используют класс `\Bitrix\Main\UserFieldTable` из D7. Чтобы создать, изменить или удалить поле — класс `CUserTypeEntity` из классического API.

`CUserTypeEntity::Add($arFields)` принимает `ENTITY_ID` (объект), `FIELD_NAME` (код с `UF_`), `USER_TYPE_ID` (тип), `XML_ID`, `SORT`, `MULTIPLE`, `MANDATORY`, `SHOW_FILTER`, `SHOW_IN_LIST`, `EDIT_IN_LIST`, `IS_SEARCHABLE`, `SETTINGS` и языковые подписи. Метод возвращает `ID` нового поля или `false`.

Для поля типа Список варианты хранятся отдельно: их добавляют через `CUserFieldEnum::SetEnumValues($fieldId, [...])`. Ключ массива должен начинаться с `n`.

Значения полей обновляют через `CUserTypeManager::Update($entityId, $itemId, $fields)`.

## Границы

- Покрывает: `UserFieldTable`, `CUserTypeEntity::Add/Update/Delete`, `CUserFieldEnum::SetEnumValues`, `CUserTypeManager::Update` и `getUfId()`.
- Не покрывает: настройки поля в интерфейсе и вывод значений в формах.
- Смежное — `@docs/cms-basics/userfields/create-and-settings.md`, `@docs/orm/orm-concepts/entity-class-and-map.md`.

## Как выбрать

- Нужно прочитать описания полей — `\Bitrix\Main\UserFieldTable`.
- Нужно создать, изменить или удалить поле — `CUserTypeEntity`.
- Нужны значения поля — `CUserTypeManager::Update()` и геттеры/сеттеры ORM.
- Нужна выборка по UF-полю в ORM — добавить в класс таблицы `getUfId()`.

## Пример

```php
$userTypeEntity = new CUserTypeEntity();

$userFields = [
    // Идентификатор сущности, к которой будет привязано поле
    'ENTITY_ID' => 'IBLOCK_3_SECTION',
    // Код поля, всегда должен начинаться с UF_
    'FIELD_NAME' => 'UF_DEV2DAY_FIELD',
    // Тип нового поля — строка
    'USER_TYPE_ID' => 'string',
    // XML_ID пользовательского свойства используется при выгрузке
    'XML_ID' => 'XML_ID_DEV2DAY_FIELD',
    // Сортировка
    'SORT' => 500,
    // Является поле множественным или нет
    'MULTIPLE' => 'N',
    // Обязательное или нет свойство
    'MANDATORY' => 'N',
    // Показывать в фильтре списка. Возможные значения: не показывать = N, точное совпадение = I,
    // поиск по маске = E, поиск по подстроке = S
    'SHOW_FILTER' => 'N',
    // Показывать в списке: Y — показывать, N — не показывать
    // Любое значение, кроме N, в том числе пустая строка, сохраняется как Y
    'SHOW_IN_LIST' => 'Y',
    // Разрешать редактирование в формах и списках: Y — разрешать, N — не разрешать
    // Любое значение, кроме N, в том числе пустая строка, сохраняется как Y
    'EDIT_IN_LIST' => 'Y',
    // Значения поля участвуют в поиске
    'IS_SEARCHABLE' => 'N',
    // Дополнительные настройки поля зависят от типа
    'SETTINGS'  => [
        'DEFAULT_VALUE' => '',
        'SIZE'  => '20',
        'ROWS'  => '1',
        'MIN_LENGTH'  => '0',
        'MAX_LENGTH'  => '0',
        'REGEXP' => '',
    ],
    // Подпись в форме редактирования
    'EDIT_FORM_LABEL' => [
        'ru' => 'Пользовательское свойство',
        'en' => 'User field',
    ],
    // Заголовок в списке
    'LIST_COLUMN_LABEL' => [
        'ru' => 'Пользовательское свойство',
        'en' => 'User field',
    ],
    // Подпись фильтра в списке
    'LIST_FILTER_LABEL' => [
        'ru' => 'Пользовательское свойство',
        'en' => 'User field',
    ],
    // Сообщение об ошибке, необязательное
    'ERROR_MESSAGE' => [
        'ru' => 'Ошибка при заполнении пользовательского свойства',
        'en' => 'An error in completing the user field',
    ],
    // Помощь
    'HELP_MESSAGE' => [
        'ru' => '',
        'en' => '',
    ],
];

$userFieldId = $userTypeEntity->Add($userFields);
```

## Параметры

Для ORM в класс таблицы добавляют статический метод `getUfId()`, возвращающий код сущности, — например, `BLOG_POST`. После этого поля доступны в запросах:

```php
$rows = MyTable::query()
    ->addSelect('UF_GRATITUDE')
    ->where('UF_GRATITUDE', '>', 50)
    ->addOrder('UF_GRATITUDE', 'DESC')
    ->fetchCollection()
;
```

Значения читают и меняют геттерами и сеттерами: `$row->getUfGratitude()`, `$row->setUfGratitude($value + 50)`, `$row->save()`.

## Антипаттерны

### ❌ Обновление USER_TYPE_ID, ENTITY_ID, FIELD_NAME или MULTIPLE
**Почему плохо:** это может вызвать ошибки связей значений и сущностей, часть значений станет недоступной.
**Как надо:** создать новое поле, перенести значения и удалить старое.

### ❌ Удаление поля без проверки использования
**Почему плохо:** значения поля удаляются вместе с ним, а код, который их читает, начинает работать с пустыми данными.
**Как надо:** перед `Delete()` убедиться, что поле нигде не используется.

### ❌ Ключи вариантов списка не с префиксом n
**Почему плохо:** `SetEnumValues()` ожидает ключи вида `n0`, `n1`. Другие ключи приводят к ошибке сохранения вариантов.
**Как надо:** нумеровать ключи как `n0`, `n1`, `n2`.

## Чек-лист

- [ ] Код поля начинается с `UF_`?
- [ ] Ключи вариантов списка имеют вид `n0`, `n1`?
- [ ] `USER_TYPE_ID`, `ENTITY_ID`, `FIELD_NAME` и `MULTIPLE` не меняются у существующего поля?
- [ ] Перед `Delete()` проверено, что поле нигде не используется?
- [ ] Для ORM-выборки в класс таблицы добавлен `getUfId()`?

## Связанные разделы

- @docs/cms-basics/userfields/create-and-settings.md — настройки поля в интерфейсе.
- @docs/cms-basics/userfields/rendering.md — вывод поля в формах и списках.
- @docs/orm/orm-concepts/entity-class-and-map.md — сущности ORM.
