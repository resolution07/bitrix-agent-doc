---
title: "API пользователей: CUser"
description: "Операции с пользователями через CUser: добавление, изменение, регистрация, смена пароля, авторизация, завершение сеанса, проверка авторизации и удаление."
ai_summary: "CUser выполняет базовые операции: Add, Update, Register, ChangePassword, Login, Authorize, Logout, IsAuthorized, Delete. Для выборки используют \\Bitrix\\Main\\UserTable, для текущего пользователя в контроллере — CurrentUser. При запуске страницы создается объект $USER с данными текущего пользователя."
tags: [bitrix, users, cuser, authorization, register]
---

# API пользователей: CUser

## Описание

Для работы с пользователями используют:

- `\Bitrix\Main\UserTable` — для выборки данных;
- `CUser` — для базовых операций: создать, изменить или удалить пользователя;
- `\Bitrix\Main\Engine\CurrentUser` — для доступа к данным текущего пользователя из действий контроллера.

При запуске страницы автоматически создается объект `$USER` с данными текущего пользователя.

```php
global $USER;

/**
 * @var \CUser $USER
 */

$userId = $USER->GetID();
```

## Границы

- Покрывает: `CUser` (`Add`, `Update`, `Register`, `ChangePassword`, `Login`, `Authorize`, `Logout`, `Delete`) и объект `$USER`.
- Не покрывает: выборку пользователей через ORM и форму пользователя в интерфейсе.
- Смежное — `@docs/cms-basics/users/queries.md`, `@docs/cms-basics/users/management.md`.

## Как выбрать

- Нужно создать или изменить пользователя — `CUser::Add()` и `Update()`.
- Нужна выборка пользователей — `UserTable::query()`.
- Нужен текущий пользователь в контроллере — `CurrentUser`.

## Пример

Добавление пользователя:

```php
$user = new CUser();
$id = $user->Add([
    "NAME" => "Иван",
    "LAST_NAME" => "Петров",
    "EMAIL" => "ipetrov@example.ru",
    "LOGIN" => "ipetrov",
    "LID" => "s1",
    "ACTIVE" => "Y",
    "GROUP_ID" => [2, 3],
    "PASSWORD" => "strong_password_123",
    "CONFIRM_PASSWORD" => "strong_password_123",
]);

if ($id > 0)
{
    echo "Пользователь добавлен, ID: " . $id;
}
else
{
    echo "Ошибка: " . $user->LAST_ERROR;
}
```

Авторизация по логину и паролю:

```php
global $USER;

/**
 * @var \CUser $USER
 */

$authResult = $USER->Login($login, $password, "Y");
if ($authResult === true)
{
    // Пользователь успешно авторизовался
    LocalRedirect("/personal/");
}
elseif ($authResult === false)
{
    ShowMessage('Не удалось авторизовать пользователя');
}
else
{
    // Вывести ошибку
    ShowMessage($authResult['MESSAGE']);
}
```

## Параметры

- `Add($arFields)` — создает пользователя, возвращает `ID` или ошибку в `LAST_ERROR`.
- `Update($id, $arFields)` — изменяет данные.
- `Register($login, $name, $lastName, $password, $confirmPassword, $email)` — регистрирует с учетом настроек сайта; при включенных проверках передайте капчу и телефон.
- `ChangePassword(...)` — проверяет текущий пароль и меняет его.
- `Login($login, $password, $remember)` — проверяет пароль и возможность входа.
- `Authorize($userId)` — авторизует без проверки пароля.
- `Logout()`, `IsAuthorized()`, `GetUserGroupArray()`, `CUser::Delete($userId)`.

## Антипаттерны

### ❌ Authorize() с идентификатором из запроса
**Почему плохо:** метод авторизует пользователя без проверки пароля. Идентификатор из `$_GET` или `$_POST` позволяет войти под любым пользователем.
**Как надо:** передавать только доверенный идентификатор, полученный после проверки прав на действие.

### ❌ Использование CUser::GetList() для выборки
**Почему плохо:** классический API не поддерживает ORM, не учитывает `getMap()` и хуже оптимизируется.
**Как надо:** выбирать данные через `\Bitrix\Main\UserTable::query()`.

### ❌ Игнорирование результата Delete()
**Почему плохо:** метод возвращает `false` при ошибке, а причина хранится в исключении приложения. Без проверки ошибка удаления остается незамеченной.
**Как надо:** проверять результат и читать `$APPLICATION->GetException()`.

## Исключения и legacy

- `CUser::GetList()` — классический API выборки; в новом коде использовать `\Bitrix\Main\UserTable::query()`.

## Чек-лист

- [ ] `Authorize()` получает идентификатор только из доверенного источника?
- [ ] Выборка выполняется через `UserTable`, а не `CUser::GetList()`?
- [ ] Результат `Delete()` проверяется, причина читается из `GetException()`?
- [ ] После `Add()` проверяется `LAST_ERROR`?
- [ ] Пароль и `CONFIRM_PASSWORD` передаются вместе?

## Связанные разделы

- @docs/cms-basics/users/queries.md — выборка пользователей и групп через ORM.
- @docs/cms-basics/users/management.md — форма пользователя.
- @docs/cms-basics/user-groups/api.md — API групп.
