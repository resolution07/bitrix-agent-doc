---
title: "Выборка пользователей и групп через ORM"
description: "Запросы к UserTable: фильтры по полям, выборка пользователей группы, получение групп пользователя и проверка членства в группе."
ai_summary: "Пользователей выбирают через \\Bitrix\\Main\\UserTable::query() с setSelect, where, whereLike и setOrder. Связь с группами доступна через GROUPS.GROUP_ID и GROUPS.GROUP. Текущий пользователь в контроллере приходит как CurrentUser, а членство в группе проверяют через GetUserGroupArray()."
tags: [bitrix, users, usertable, orm, groups, currentuser]
---

# Выборка пользователей и групп через ORM

## Описание

Для выборки пользователей используют `\Bitrix\Main\UserTable`. Объектная модель позволяет строить фильтры, сортировку и выбирать связанные группы без ручных join'ов.

Текущего пользователя в действиях контроллера получают через `\Bitrix\Main\Engine\CurrentUser` — это предпочтительнее глобального `$USER`, потому что объект передается явно и не зависит от глобального состояния.

## Границы

- Покрывает: `UserTable::query()`, фильтры и сортировку, связь `GROUPS`, `CurrentUser` и проверку членства в группе.
- Не покрывает: создание и изменение пользователей, API групп.
- Смежное — `@docs/cms-basics/users/api.md`, `@docs/orm/querying-data/getlist-basics.md`.

## Как выбрать

- Нужен текущий пользователь в контроллере — `CurrentUser` с атрибутом `#[Authentication]`.
- Нужны данные текущего пользователя вне контроллера — `$USER` и `GetUserGroupArray()`.
- Нужны группы пользователя — связь `GROUPS.GROUP` в `setSelect()`.

## Пример

Выборка пользователей с именем `Иван` и фамилией `Петров`:

```php
use Bitrix\Main\UserTable;

$users = UserTable::query()
    ->setSelect(['ID', 'NAME', 'LAST_NAME', 'EMAIL'])
    ->where('ACTIVE')
    ->where('NAME', 'Иван')
    ->whereLike('LAST_NAME', 'Петров%')
    ->setOrder(['LAST_LOGIN' => 'DESC'])
    ->fetchCollection()
;
/**
 * @var \Bitrix\Main\EO_User $user
 */
foreach ($users as $user)
{
    $user->getName();
    $user->getEmail();
}
```

Активные администраторы (группа с `ID=1`):

```php
$users = \Bitrix\Main\UserTable::query()
    ->setSelect(['ID', 'NAME', 'EMAIL'])
    ->setFilter([
        'GROUPS.GROUP_ID' => 1,
        '=ACTIVE' => 'Y',
    ])
    ->fetchCollection()
;
```

Группы пользователя с периодом участия:

```php
$users = \Bitrix\Main\UserTable::query()
    ->setSelect(['ID', 'GROUPS.GROUP'])
    ->setLimit(1)
    ->fetchCollection()
;

foreach ($users as $user)
{
    foreach ($user->getGroups() as $userGroup)
    {
        $activeTo = $userGroup->getDateActiveTo();
        $activeFrom = $userGroup->getDateActiveFrom();

        $group = $userGroup->getGroup();
        $groupName = $group->getName();
    }
}
```

Проверка членства текущего пользователя в группе:

```php
global $USER;

$groupId = 3;
if (in_array($groupId, $USER->GetUserGroupArray()))
{
    # code...
}
```

В контроллере данные текущего пользователя читают из `CurrentUser`:

```php
class Example extends Controller
{
    #[Authentication]
    public function saveAction(CurrentUser $user)
    {
        $login = $user->getLogin();
        $name  = $user->getFirstName();
    }
}
```

## Антипаттерны

### ❌ Выборка без setSelect и limit на большой таблице
**Почему плохо:** выбираются все поля и все пользователи, что на крупном портале дает лишнюю нагрузку и расход памяти.
**Как надо:** перечислять нужные поля в `setSelect()` и ограничивать выборку `setLimit()`.

### ❌ Фильтр по группе через отдельный запрос в цикле
**Почему плохо:** возникает N+1 запрос на каждого пользователя, и страница замедляется пропорционально числу записей.
**Как надо:** использовать связь `GROUPS.GROUP_ID` в фильтре или выбирать `GROUPS.GROUP` вместе с пользователями.

### ❌ Использование $USER в контроллере вместо CurrentUser
**Почему плохо:** глобальный объект зависит от контекста страницы, его сложнее тестировать, а в действиях без авторизации он может быть неинициализирован.
**Как надо:** объявлять аргумент `CurrentUser` и при необходимости ставить атрибут `#[Authentication]`.

## Чек-лист

- [ ] В `setSelect()` перечислены только нужные поля?
- [ ] Выборка ограничена `setLimit()` там, где не нужны все записи?
- [ ] Связь с группами берется через `GROUPS`, а не отдельным запросом в цикле?
- [ ] В контроллере используется `CurrentUser`, а не глобальный `$USER`?
- [ ] Период участия учитывается через `getDateActiveFrom()` и `getDateActiveTo()`?

## Связанные разделы

- @docs/cms-basics/users/api.md — операции CUser.
- @docs/cms-basics/user-groups/api.md — выборка групп.
- @docs/orm/querying-data/getlist-basics.md — основы выборки в ORM.
