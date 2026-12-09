---
title: "Шаблоны меню"
description: "Системные шаблоны компонента bitrix:menu, порядок создания собственного шаблона, структура template.php и обязательное экранирование TEXT, LINK и PARAMS."
ai_summary: "Шаблон меню — шаблон компонента bitrix:menu; системные лежат в /bitrix/components/bitrix/menu/templates. Шаблон состоит из пролога с проверкой доступа, цикла по $arResult и эпилога. Компонент не экранирует TEXT, LINK и PARAMS, поэтому перед выводом нужен htmlspecialcharsbx(). Изменение $arResult выполняется в result_modifier.php, а не в template.php."
tags: [bitrix, menu, menu-template, escaping, result-modifier]
---

# Шаблоны меню

## Описание

Шаблон меню — это шаблон компонента `bitrix:menu`. Системные шаблоны расположены в `/bitrix/components/bitrix/menu/templates`. Можно выбрать готовый шаблон в настройках компонента, создать свой или скопировать и отредактировать существующий.

Системные шаблоны:

- `.default` — вертикальный шаблон без визуального разделения уровней; при `MAX_LEVEL = 1` пропускает пункты с `DEPTH_LEVEL > 1`;
- `tree` — древовидный вертикальный, передает структуру сайта;
- `vertical_multilevel` — вертикальное выпадающее меню, подменю появляется при наведении;
- `grey_tabs`, `blue_tabs` — горизонтальные шаблоны в виде вкладок;
- `horizontal_multilevel` — горизонтальное выпадающее меню.

Каждый шаблон состоит из трех частей: пролог (проверка доступа), тело (цикл по пунктам меню) и эпилог (закрытие тегов). Стили задают в файле `style.css` в папке шаблона.

## Границы

- Покрывает: системные шаблоны `bitrix:menu`, три части шаблона, файл `style.css`, экранирование `TEXT`, `LINK` и `PARAMS`, правила `template.php`.
- Не покрывает: параметры компонента `bitrix:menu`, файлы меню и массив `$aMenuLinks`.
- Смежное — `@docs/cms-basics/menu/component.md`, `@docs/cms-basics/styles/component-and-extension.md`.

## Как выбрать

- Нужна простая вертикальная навигация — шаблон `.default` или `tree`.
- Нужно подменю по наведению — `vertical_multilevel` или `horizontal_multilevel`.
- Нужны горизонтальные вкладки — шаблоны `grey_tabs` или `blue_tabs`.

## Пример

Шаблон на основе `.default` с экранированием данных:

```php
<?php
if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
?>
<?php if (!empty($arResult)) { ?>
<ul class="left-menu">
<?php
foreach ($arResult as $arItem) {
    if ((int)$arParams['MAX_LEVEL'] === 1 && (int)$arItem['DEPTH_LEVEL'] > 1) {
        continue;
    }

    $text = htmlspecialcharsbx((string)$arItem['TEXT'], ENT_COMPAT, false);
    $link = htmlspecialcharsbx((string)$arItem['LINK']);
    ?>
    <li>
        <a href="<?= $link ?>"<?= $arItem['SELECTED'] ? ' class="selected"' : '' ?>><?= $text ?></a>
    </li>
    <?php
}
?>
</ul>
<?php } ?>
```

Правила оформления:

- в `template.php` только вывод; фильтрация, группировка и изменение `$arResult` — в `result_modifier.php`;
- не создавать функции вывода вида `$renderLink`;
- не использовать альтернативный синтаксис `foreach (...): ... endforeach;` и `if (...): ... endif;`, только блоки `{}`;
- `TEXT`, `LINK`, `PARAMS` экранировать через `htmlspecialcharsbx()`.

## Антипаттерны

### ❌ Вывод TEXT, LINK или PARAMS без экранирования
**Почему плохо:** компонент `bitrix:menu` не экранирует эти значения при подготовке `$arResult`. Вставка в HTML или в атрибут создает риск XSS и ломает разметку.
**Как надо:** применять `htmlspecialcharsbx()` для ссылки и текста. Для `bitrix:menu.sections` названия уже экранированы, поэтому третий аргумент равен `false`.

### ❌ Доверие к любому адресу в пункте меню
**Почему плохо:** экранирование не проверяет адрес ссылки, поэтому в меню может попасть `javascript:` или внешний небезопасный URL.
**Как надо:** хранить в меню только разрешенные адреса — пути сайта и ссылки с протоколом HTTPS.

### ❌ Правка системного шаблона в /bitrix/components/
**Почему плохо:** изменения теряются при обновлении продукта, а поведение компонента расходится с поставкой.
**Как надо:** скопировать шаблон в шаблон сайта (`/local/templates/<шаблон_сайта>/components/bitrix/menu/<шаблон>/`) и править копию.

## Чек-лист

- [ ] `TEXT`, `LINK` и `PARAMS` экранируются через `htmlspecialcharsbx()`?
- [ ] Изменение `$arResult` находится в `result_modifier.php`, а не в `template.php`?
- [ ] В `template.php` нет альтернативного синтаксиса `foreach` и `if`?
- [ ] В меню хранятся только разрешенные адреса сайта и HTTPS-ссылки?
- [ ] Правка ведется в копии шаблона в `/local/templates/`, а не в `/bitrix/components/`?

## Связанные разделы

- @docs/cms-basics/menu/component.md — параметры компонента и состав $arResult.
- @docs/cms-basics/menu/examples.md — примеры древовидного и графического меню.
- @docs/cms-basics/styles/component-and-extension.md — стили шаблона компонента.
- @docs/cms-basics/site-templates/template-conventions.md — общие соглашения по шаблонам, Asset, Loc и result_modifier.
