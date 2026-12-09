---
title: "API групп пользователей"
description: "Класс CGroup и таблицы GroupTable и UserGroupTable: создание, обновление, удаление групп, выборка групп и пользователей группы."
ai_summary: "Для базовых операций с группами используют CGroup (Add, Update, Delete), для выборки — \\Bitrix\\Main\\GroupTable и \\Bitrix\\Main\\UserGroupTable. Настройки безопасности читают через CUser::getPolicy и RulesCollection. Выборка UserGroupTable включает записи независимо от периода участия."
tags: [bitrix, user-groups, cgroup, grouptable, usergrouptable]
---

# API групп пользователей

## Описание

Для работы с группами пользователей предназначены:

- класс `CGroup` — для базовых операций: создать, изменить или удалить группу;
- классы `\Bitrix\Main\GroupTable` и `\Bitrix\Main\UserGroupTable` — для выборки данных;
- метод `CUser::getPolicy` и класс `Bitrix\Main\Authentication\Policy\RulesCollection` — для работы с настройками безопасности группы.

`CGroup::Add()` принимает `ACTIVE`, `NAME`, `DESCRIPTION`, `STRING_ID` и опциональный `USER_ID` — массив пользователей, которых нужно сразу добавить в группу. При ошибке текст сохраняется в `LAST_ERROR`.

## Границы

- Покрывает: `CGroup` (`Add`, `Update`, `Delete`), `GroupTable`, `UserGroupTable`, `CUser::getPolicy` и `RulesCollection`.
- Не покрывает: интерфейс настройки групп и политики безопасности, выборку пользователей.
- Смежное — `@docs/cms-basics/user-groups/overview-and-settings.md`, `@docs/cms-basics/users/api.md`.

## Как выбрать

- Нужно создать, изменить или удалить группу — `CGroup`.
- Нужна выборка групп — `GroupTable` или `UserGroupTable`.
- Нужны настройки безопасности группы — `CUser::getPolicy` и `RulesCollection`.

## Параметры

- `CGroup::Add($arFields)` — создает группу, возвращает `ID` или `false`.
- `CGroup::Update($id, $arFields)` — обновляет группу.
- `CGroup::Delete($id)` — удаляет группу, возвращает `false` при ошибке.
- `GroupTable::getList()` — выборка групп.
- `UserGroupTable::getList()` — записи о принадлежности пользователей к группам.

## Пример

Создание группы:

```php
$group = new CGroup();
$newGroupId = $group->Add([
    'ACTIVE'      => 'Y',
    'NAME'        => 'Имя группы',
    'DESCRIPTION' => 'Описание группы',
    'STRING_ID'   => 'GROUP_1',
    'USER_ID'     => [128, 134], // Опционально: добавить пользователей при создании
]);

if ($newGroupId > 0)
{
    echo "Группа добавлена, ID: " . $newGroupId;
}
else
{
    echo "Ошибка: " . $group->LAST_ERROR;
}
```

Выборка активных групп:

```php
$groups = \Bitrix\Main\GroupTable::getList([
    'select' => ['ID', 'NAME'],
    'filter' => ['=ACTIVE' => 'Y'],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

Выборка пользователей группы (ID `1` — администраторы):

```php
$userGroups = \Bitrix\Main\UserGroupTable::getList([
    'select' => ['USER_ID', 'GROUP_ID', 'DATE_ACTIVE_FROM', 'DATE_ACTIVE_TO'],
    'filter' => ['=GROUP_ID' => 1],
])->fetchAll();
```

## Антипаттерны

### ❌ Удаление групп 1 и 2 через API
**Почему плохо:** это служебные группы. `CGroup::Delete()` вернет `false`, а ошибка не всегда очевидна, поэтому код продолжит работу с неверными предположениями.
**Как надо:** проверять идентификатор перед удалением и не пытаться удалять группы `1` и `2`.

### ❌ Фильтрация участников группы по DATE_ACTIVE_TO на уровне запроса без учета периода
**Почему плохо:** `UserGroupTable::getList()` включает записи независимо от периода участия. Истекшее участие останется в выборке и даст неверный состав группы.
**Как надо:** учитывать `DATE_ACTIVE_FROM` и `DATE_ACTIVE_TO` в коде или использовать проверки прав средствами ядра.

## Чек-лист

- [ ] Группа создается и изменяется через `CGroup`, а не прямым SQL?
- [ ] Выборка групп и участников идет через `GroupTable` и `UserGroupTable`?
- [ ] Перед `CGroup::Delete()` проверяется, что `ID` не равен 1 или 2?
- [ ] При подсчете состава группы учитываются `DATE_ACTIVE_FROM` и `DATE_ACTIVE_TO`?
- [ ] Текст ошибки читается из `LAST_ERROR`, а не игнорируется?

## Связанные разделы

- @docs/cms-basics/user-groups/overview-and-settings.md — интерфейс группы и политики безопасности.
- @docs/cms-basics/users/api.md — API пользователей.
- @docs/security/access-control.md — модель прав доступа.
