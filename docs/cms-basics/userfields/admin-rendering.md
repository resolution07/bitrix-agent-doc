---
title: "Вывод полей в административных формах и списках"
description: "GetEditFormHTML, EditFormTab и EditFormShowTab, колонки AdminListAddHeaders, значения AddUserFields, фильтр AdminListAddFilter и подключение usertype.js."
ai_summary: "GetEditFormHTML() формирует строку одного поля с подписью и подсказкой, EditFormTab() и EditFormShowTab() выводят все поля объекта. В списке AdminListAddHeaders() добавляет колонки, AddUserFields() — значения, три метода AdminListAddFilterFields/ShowFilter/AddFilter собирают фильтр. ShowScript() подключает usertype.js."
tags: [bitrix, userfields, geteditformhtml, adminlist, filter]
---

# Вывод полей в административных формах и списках

## Описание

Административная форма получает готовую строку таблицы с подписью поля, подсказкой и HTML-контролом. Можно вывести одно поле или все поля объекта сразу.

`GetEditFormHTML($bVarsFromForm, $form_value, $arUserField)` принимает три позиционных аргумента: брать ли значение из отправленной формы, текущее значение и описание поля.

`EditFormTab($entityId)` возвращает описание вкладки, `EditFormShowTab($entityId, false, $itemId)` заполняет ее строками полей и сам вызывает `GetEditFormHTML()` для каждого поля. Если у пользователя есть право на запись, метод дополнительно выводит ссылку на страницу настройки полей.

Значения из отправленной формы собирают методом `EditFormAddFields()` — он берет `$_POST` и `$_FILES` только для полей с `EDIT_IN_LIST = Y`.

## Границы

- Покрывает: `GetEditFormHTML`, `EditFormTab`, `EditFormShowTab`, `AdminListAddHeaders`, `AddUserFields`, методы фильтра и `ShowScript`.
- Не покрывает: вывод полей в публичной части и настройки поля в интерфейсе.
- Смежное — `@docs/cms-basics/userfields/rendering.md`, `@docs/cms-basics/admin-panel/panel-api.md`.

## Как выбрать

- Нужно вывести одно поле — `GetEditFormHTML()`.
- Нужна вся вкладка полей объекта — `EditFormTab()` и `EditFormShowTab()`.
- Нужны колонки и значения в списке — `AdminListAddHeaders()` и `AddUserFields()`.
- Нужен фильтр по полям — `AdminListAddFilterFields()`, `AdminListShowFilter()`, `AdminListAddFilter()`.

## Параметры

`AdminListAddHeaders()` учитывает настройки поля: `SHOW_IN_LIST = Y` добавляет колонку, `LIST_COLUMN_LABEL` задает заголовок, `MULTIPLE = N` разрешает сортировку. `GetEditFormHTML()` берет `EDIT_FORM_LABEL`, `HELP_MESSAGE` и `MANDATORY`.

`ShowScript()` добавляет в head скрипт `/bitrix/js/main/usertype.js`. `AddUserField()` вызывает его сам, в своих формах вызывайте один раз до вывода контролов.

## Пример

Колонки и значения в списке:

```php
while ($item = $result->Fetch())
{
    $row = $adminList->AddRow($item['ID'], $item);
    $USER_FIELD_MANAGER->AddUserFields($entityId, $item, $row);
}
```

Фильтр собирают три метода: `AdminListAddFilterFields()` добавляет имена контролов вида `find_UF_PHONE` (для `datetime` — еще `_from` и `_to`), `AdminListShowFilter()` выводит строки фильтра, `AdminListAddFilter()` строит условия выборки.

```php
global $USER_FIELD_MANAGER;

$entityId = 'MY_ENTITY';

$filterFields = ['find_id'];
$USER_FIELD_MANAGER->AdminListAddFilterFields($entityId, $filterFields);

$filter = [];
$USER_FIELD_MANAGER->AdminListAddFilter($entityId, $filter);
```

## Антипаттерны

### ❌ Ожидание, что GetEditFormHTML() заблокирует поле при EDIT_IN_LIST = N
**Почему плохо:** настройку обрабатывает шаблон типа, а не сам метод. Без соответствующего шаблона контрол останется редактируемым.
**Как надо:** проверять настройку в шаблоне типа; для `date` и `datetime` шаблоны показывают значение вместо контрола.

### ❌ Сохранение списка без AdminListPrepareFields()
**Почему плохо:** в массив попадут значения полей с `EDIT_IN_LIST`, отличным от `Y`, и пользователь изменит то, что редактировать не должен.
**Как надо:** вызывать `AdminListPrepareFields($entityId, $fields)` перед сохранением.

### ❌ Показ поля в фильтре при SHOW_FILTER = N или типе file
**Почему плохо:** методы фильтра пропускают такие поля, поэтому контрол в форме появится без работающего условия, либо условие не совпадет с ожиданием.
**Как надо:** задавать `SHOW_FILTER` осознанно; помнить, что `I` — точное совпадение, `S` — подстрока, другое значение — маска.

## Чек-лист

- [ ] Перед выводом контролов вызван `ShowScript()`?
- [ ] Перед сохранением списка вызван `AdminListPrepareFields()`?
- [ ] `EDIT_IN_LIST` проверяется в шаблоне типа, а не ожидается от `GetEditFormHTML()`?
- [ ] `SHOW_FILTER` задан осознанно, включая тип `file`?
- [ ] Для колонки заданы `SHOW_IN_LIST = Y` и `LIST_COLUMN_LABEL`?

## Связанные разделы

- @docs/cms-basics/userfields/rendering.md — вывод в публичной части.
- @docs/cms-basics/userfields/create-and-settings.md — настройки SHOW_IN_LIST и SHOW_FILTER.
- @docs/cms-basics/admin-panel/panel-api.md — кнопки и тулбар в административном интерфейсе.
