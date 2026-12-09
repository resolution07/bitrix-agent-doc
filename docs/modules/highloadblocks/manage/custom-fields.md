---
title: "Пользовательские поля Highload-блока"
description: "CUserTypeEntity::Add для UF_*, обязательные и множественные поля, Update, Delete и ограничения смены кода и типа."
ai_summary: "ENTITY_ID формируется через compileEntityId как HLBLOCK_<ID>. Add создает поле, MULTIPLE=Y добавляет хранилище значений, MANDATORY=Y включает обязательность. Update не меняет ENTITY_ID, FIELD_NAME, USER_TYPE_ID и MULTIPLE. Удаление необратимо."
tags: [bitrix, highloadblock, userfields, cusertypeentity, fields, multiple]
---

# Пользовательские поля Highload-блока

## Описание

Пользовательские поля задают структуру записи. Для блока с идентификатором `7`
передавайте в `ENTITY_ID` значение `HLBLOCK_7`. Метод
`HighloadBlockTable::compileEntityId()` автоматически формирует этот
идентификатор.

Основные параметры поля: `ENTITY_ID`, `FIELD_NAME` вида `UF_*`,
`USER_TYPE_ID` (`string`, `integer`, `file` и другие), `MULTIPLE`,
`MANDATORY`, `SORT`, `SETTINGS`, а также подписи `EDIT_FORM_LABEL`,
`LIST_COLUMN_LABEL` и `LIST_FILTER_LABEL`.

Окончание `_REF` зарезервировано для ORM-ссылок, поэтому модуль отклоняет
такое имя поля.

Метод `Add()` возвращает идентификатор поля или `false`. При ошибке класс
записывает исключение в объект приложения. После добавления поля модуль изменяет
схему таблицы блока. Продолжите работу с записями в новом запросе.

`Update()` изменяет обязательность, сортировку, подписи и настройки типа.
Метод не изменяет `ENTITY_ID`, `FIELD_NAME`, `USER_TYPE_ID` и `MULTIPLE`:
класс исключает эти параметры из обновления. При обновлении подписей передайте
все нужные виды подписей для всех языков, иначе сохраненные значения будут
заменены.

## Границы

- Покрывает: `CUserTypeEntity::Add()` для полей `UF_*`, `ENTITY_ID` из `compileEntityId()`, `MULTIPLE`, `MANDATORY`, `Update()` и `Delete()`.
- Не покрывает: создание блока и обновление ORM-карты после изменения полей.
- Создание блока — `@docs/modules/highloadblocks/manage/create-block.md`; обновление карты — `@docs/modules/highloadblocks/architecture/structure-changes.md`.

## Параметры

- `compileEntityId($highloadBlockId)` — `HLBLOCK_<ID>`.
- `FIELD_NAME` — код `UF_*`, без окончания `_REF`.
- `USER_TYPE_ID` — тип поля.
- `MULTIPLE` — `Y` создает множественное поле.
- `MANDATORY` — `Y` включает обязательность.
- `SHOW_FILTER` — `N`, `I`, `E` или `S`.
- `Add()`, `Update()`, `Delete()` — операции с полем.

## Пример

```php
global $APPLICATION;

$userTypeEntity = new \CUserTypeEntity();
$entityId = HighloadBlockTable::compileEntityId($highloadBlockId);

$userField = \CUserTypeEntity::GetList([], [
    'ENTITY_ID' => $entityId,
    'FIELD_NAME' => 'UF_NAME',
])->Fetch();

if (!$userField)
{
    $userFieldId = $userTypeEntity->Add([
        'ENTITY_ID' => $entityId,
        'FIELD_NAME' => 'UF_NAME',
        'USER_TYPE_ID' => 'string',
        'SORT' => 100,
        'MULTIPLE' => 'N',
        'MANDATORY' => 'Y',
        'SETTINGS' => ['DEFAULT_VALUE' => ''],
        'EDIT_FORM_LABEL' => ['ru' => 'Название', 'en' => 'Name'],
    ]);

    if (!$userFieldId)
    {
        $exception = $APPLICATION->GetException();
        $message = $exception
            ? $exception->GetString()
            : 'Не удалось создать пользовательское поле';

        throw new \RuntimeException($message);
    }
}
```

## Антипаттерны

### ❌ Попытка изменить код или тип через `Update()`
**Почему плохо:** класс игнорирует `FIELD_NAME`, `USER_TYPE_ID` и `MULTIPLE`. Код будет считать, что структура изменена.
**Как надо:** создать новое поле, перенести значения, переключить код приложения и удалить прежнее.

### ❌ Повторный `Add()` без проверки существования
**Почему плохо:** метод вернет ошибку, а установочный скрипт станет неидемпотентным.
**Как надо:** искать поле по `ENTITY_ID` и `FIELD_NAME` и добавлять только отсутствующее.

### ❌ Создание поля с окончанием `_REF`
**Почему плохо:** окончание зарезервировано для ORM-ссылки, модуль отклонит имя.
**Как надо:** выбирать код без `_REF`.

## Чек-лист

- [ ] `ENTITY_ID` получен через `compileEntityId()` и имеет вид `HLBLOCK_<ID>`?
- [ ] Код поля не оканчивается на `_REF`?
- [ ] Перед `Add()` поле ищется по `ENTITY_ID` и `FIELD_NAME`?
- [ ] `Update()` не используется для смены `FIELD_NAME`, `USER_TYPE_ID` и `MULTIPLE`?
- [ ] При обновлении подписей переданы значения для всех нужных языков?

## Связанные разделы

- @docs/modules/highloadblocks/manage/create-block.md — создание блока.
- @docs/modules/highloadblocks/architecture/structure-changes.md — обновление карты.
- @docs/modules/highloadblocks/relations/linkage.md — поле типа `hlblock`.
- @docs/cms-basics/userfields/overview.md — общие типы полей.
