---
title: "Подключение компонента: IncludeComponent"
description: "Вызов $APPLICATION->IncludeComponent: полное имя компонента, шаблон, массив параметров, родительский компонент, настройки HIDE_ICONS и ACTIVE_COMPONENT, возврат $arResult."
ai_summary: "Компонент подключается методом $APPLICATION->IncludeComponent($componentName, $componentTemplate, $arParams, $parentComponent, $arFunctionParams, $returnResult). Ключ HIDE_ICONS='Y' скрывает кнопки в режиме правки, ACTIVE_COMPONENT='N' отключает выполнение, $returnResult=true возвращает массив $arResult."
tags: [bitrix, components, includecomponent, api]
---

# Подключение компонента: IncludeComponent

## Описание

Подключение компонента выполняется через метод `$APPLICATION->IncludeComponent()`. Метод принимает полное имя компонента с пространством имен, имя шаблона, массив параметров и дополнительные настройки вызова.

## Границы

- Покрывает: `$APPLICATION->IncludeComponent()`, аргументы `$componentName`, `$componentTemplate`, `$arParams`, `$parentComponent`, `$arFunctionParams`, `$returnResult` и ключи `HIDE_ICONS`, `ACTIVE_COMPONENT`.
- Не покрывает: внутреннюю структуру компонента и наследование.
- Смежное — `@docs/framework/components/component-structure.md` — структура; `@docs/framework/components/component-inheritance.md` — наследование.

## Как выбрать

- Если нужен `$arResult` в вызывающем коде — `$returnResult = true`.
- Если нужен шаблон по умолчанию — пустая строка в `$componentTemplate`, иначе — имя шаблона.
- Если компонент в режиме правки не должен показывать кнопки — `HIDE_ICONS => 'Y'`.

## Пример

```php
<?php
$APPLICATION->IncludeComponent(
    $componentName,
    $componentTemplate,
    $arParams = array(),
    $parentComponent = null,
    $arFunctionParams = array(),
    $returnResult = false
);
?>
```

1. `$componentName` — полное имя компонента с указанием пространства имен.

2. `$componentTemplate` — имя шаблона компонента. Если используется шаблон по умолчанию, оставьте пустую строку.

3. `$arParams` — массив параметров, передаваемых компоненту.

4. `$parentComponent` — объект родительского компонента или `null`, если родительский компонент отсутствует.

5. `$arFunctionParams` — настройки вызова компонента. Метод учитывает два ключа массива:

   - `HIDE_ICONS` — если `Y`, в режиме правки не выводятся кнопки управления компонентом,

   - `ACTIVE_COMPONENT` — если `N`, компонент не выполняется.

6. `$returnResult` — если `true`, метод возвращает массив `$arResult` компонента. По умолчанию метод возвращает то, что вернул сам компонент, например результат `executeComponent()`.

Пример подключения компонента меню:

```php
<?php
$APPLICATION->IncludeComponent(
    "bitrix:menu",
    "horizontal_multilevel",
    [
        "ROOT_MENU_TYPE" => "top",
        "MAX_LEVEL" => "3",
        "CHILD_MENU_TYPE" => "left",
        "USE_EXT" => "Y",
        "MENU_CACHE_TYPE" => "A",
        "MENU_CACHE_TIME" => "3600",
        "MENU_CACHE_USE_GROUPS" => "Y",
        "MENU_CACHE_GET_VARS" => []
    ]
);?>
```

## Чек-лист

- [ ] Имя компонента передано полностью с пространством имен?
- [ ] Шаблон задан именем или пустой строкой для шаблона по умолчанию?
- [ ] `$returnResult = true` используется только там, где нужен `$arResult`?
- [ ] Все параметры переданы в `$arParams`, а не установлены глобально?
- [ ] Родительский компонент передается в `$parentComponent` только для вложенного вызова?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила проектирования компонента.
- @docs/framework/components/component-structure.md — структура и размещение компонентов.
- @docs/framework/components/component-inheritance.md — наследование компонентов и передача параметров.
