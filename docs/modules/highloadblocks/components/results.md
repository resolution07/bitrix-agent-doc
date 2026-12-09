---
title: "Результаты компонентов и собственные шаблоны"
description: "Ключи $arResult списка и детального просмотра, подготовленный HTML полей, копирование шаблона в /local и экранирование."
ai_summary: "Список передает rows, fields, tableColumns, sort_id, sort_type и nav_object. Детальный просмотр — ERROR, row и fields. В rows значения полей с SHOW_IN_LIST=Y уже преобразованы в HTML, в row — сырые. Шаблон копируют в /local/templates."
tags: [bitrix, highloadblock, components, arresult, templates, escaping]
---

# Результаты компонентов и собственные шаблоны

## Описание

Оба компонента передают данные в шаблон через `$arResult`, но формат значений
различается.

Компонент списка передает ключи: `rows` — записи блока, где `ID` остается
исходным значением, а значения полей с `SHOW_IN_LIST = Y` преобразованы в
готовый HTML; `fields` — метаданные полей; `tableColumns` — коды столбцов;
`sort_id` и `sort_type` — фактическая сортировка; `nav_object` — объект
`Bitrix\Main\UI\PageNavigation`, ключ существует только при положительном
`ROWS_PER_PAGE`. Ключи `NAV_STRING`, `NAV_PARAMS`, `NAV_NUM` оставлены пустыми
для совместимости.

Не применяйте `htmlspecialcharsbx()` к подготовленному HTML отображаемого
пользовательского поля: разметка типа поля появится как текст. Сырые значения
полей, которые не входят в `tableColumns`, нужно форматировать или экранировать
отдельно.

Компонент детального просмотра передает `ERROR` — пустую строку или текст
ошибки, `row` — исходные значения записи и `fields` — метаданные полей с
подготовленными данными. Ключ `row` отсутствует при ошибке блока или прав
и содержит `false`, если запись не найдена. В отличие от списка, значения
в `row` не преобразованы в HTML.

Не изменяйте файлы в `/bitrix/components/bitrix/`: обновление продукта может
заменить изменения. Скопируйте шаблон в
`/local/templates/<шаблон_сайта>/components/bitrix/<имя_компонента>/<имя_копии>/`
и передайте имя копии вторым аргументом `IncludeComponent()`.

## Границы

- Покрывает: ключи `$arResult` списка и детального просмотра, HTML полей из `getListView()`, копирование шаблона в `/local`.
- Не покрывает: параметры компонентов и экранирование в шаблонах CMS.
- Параметры списка — `@docs/modules/highloadblocks/components/list.md`; просмотр — `@docs/modules/highloadblocks/components/view.md`.

## Параметры

- `rows`, `fields`, `tableColumns` — результат списка.
- `sort_id`, `sort_type`, `nav_object` — сортировка и навигация.
- `ERROR`, `row`, `fields` — результат детального просмотра.
- `$USER_FIELD_MANAGER->getListView($field, $value)` — HTML представления поля.
- `htmlspecialcharsbx()` — экранирование простых строк.

## Пример

```php
<?php
if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
?>

<ul>
    <?php foreach ($arResult['rows'] as $row): ?>
        <li>
            <a href="/directory/view.php?BLOCK_ID=<?= (int)$arParams['BLOCK_ID'] ?>&amp;ID=<?= (int)$row['ID'] ?>">
                <?= $row['UF_NAME'] ?>
            </a>
        </li>
    <?php endforeach; ?>
</ul>
```

```php
<?php
if (!empty($arResult['ERROR']))
{
    ShowError($arResult['ERROR']);

    return;
}

global $USER_FIELD_MANAGER;

$name = htmlspecialcharsbx((string)$arResult['row']['UF_NAME']);
$fileField = $arResult['fields']['UF_FILE'];
$fileHtml = $USER_FIELD_MANAGER->getListView(
    $fileField,
    $arResult['row']['UF_FILE']
);
?>

<h1><?= $name ?></h1>
<div><?= $fileHtml ?></div>
```

## Антипаттерны

### ❌ Повторное экранирование `getListView()`
**Почему плохо:** метод возвращает готовый HTML, повторное экранирование покажет разметку текстом.
**Как надо:** выводить результат без дополнительного экранирования.

### ❌ Вывод `row['UF_NAME']` без экранирования
**Почему плохо:** значения детального просмотра не преобразованы в HTML, возможна XSS.
**Как надо:** экранировать простые строки через `htmlspecialcharsbx()`.

### ❌ Правка файлов в `/bitrix/components/bitrix/`
**Почему плохо:** обновление продукта перезапишет изменения.
**Как надо:** копировать шаблон в `/local/templates`.

## Чек-лист

- [ ] Подготовленный HTML отображаемого поля не экранируется повторно?
- [ ] Сырые значения из `row` экранируются через `htmlspecialcharsbx()`?
- [ ] Шаблон скопирован в `/local/templates`, а файлы в `/bitrix/components/bitrix/` не изменены?
- [ ] Ключ `nav_object` используется только при положительном `ROWS_PER_PAGE`?
- [ ] При заполненном `ERROR` шаблон выводит ошибку и прекращает работу?

## Связанные разделы

- @docs/modules/highloadblocks/components/list.md — параметры списка.
- @docs/modules/highloadblocks/components/view.md — детальный просмотр.
- @docs/framework/components/component-basics.md — структура компонентов и шаблонов.
- @docs/cms-basics/styles/css-placement.md — стили шаблона.
