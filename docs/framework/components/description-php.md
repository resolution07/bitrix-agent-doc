---
title: "Файл .description.php: описание компонента"
description: "Назначение файла .description.php, массив $arComponentDescription, ключи NAME, DESCRIPTION, ICON, PATH, AREA_BUTTONS, CACHE_PATH, COMPLEX, защита B_PROLOG_INCLUDED и автоматическая загрузка языкового файла."
ai_summary: ".description.php описывает компонент для визуального редактора и не участвует в работе на странице. В начале файла стоит проверка B_PROLOG_INCLUDED, затем заполняется $arComponentDescription с именем, описанием, иконкой, положением в дереве PATH, кнопками и флагами CACHE_PATH и COMPLEX. Loc::loadMessages не нужен: ядро загружает lang/<lang>/.description.php автоматически."
tags: [bitrix, components, description-php, visual-editor, arcomponentdescription, b-prolog-included]
---

# Файл .description.php: описание компонента

## Описание

Файл `.description.php` используется для описания компонента и его отображения в визуальном редакторе и других инструментах Bitrix. Этот файл не участвует в работе компонента на странице.

Визуальный редактор — это специальный инструмент для редактирования информации на сайте. Позволяет выполнять задачи от простого набора текста и вставки изображений до настройки компонентов.

В начале файла ставят проверку `B_PROLOG_INCLUDED`:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

`Loc::loadMessages()` в `.description.php` не нужен: ядро загружает `lang/<lang>/.description.php` автоматически перед подключением файла.

## Границы

- Покрывает: `.description.php`, массив `$arComponentDescription`, ключи `NAME`, `DESCRIPTION`, `ICON`, `PATH`, `AREA_BUTTONS`, `CACHE_PATH`, `COMPLEX`.
- Не покрывает: входные параметры компонента и структуру папки.
- Смежное — `@docs/framework/components/parameters-php.md` — параметры; `@docs/framework/components/component-structure.md` — структура.

## Параметры

Файл содержит массив `$arComponentDescription`, который описывает основные характеристики компонента. Ключи массива:

- `NAME` — название компонента;
- `DESCRIPTION` — описание компонента;
- `ICON` — путь к значку;
- `PATH` — массив описывает расположение в дереве компонентов:
  - `ID` — уникальный код ветки;
  - `NAME` — название ветки;
  - `CHILD` — подчиненная ветка;
- `AREA_BUTTONS` — пользовательские кнопки для режима редактирования;
- `CACHE_PATH` — если `Y`, отображается кнопка очистки кеша;
- `COMPLEX` — `Y` для комплексного компонента, для обычного компонента ключ значения не имеет.

**Особенности**

**PATH.** Если этот ключ не задан, компонент не будет отображаться в визуальном редакторе.

**Дерево компонентов.** Ограничено тремя уровнями. Чаще всего оно двухуровневое. Служебные названия первого уровня зарезервированы и их использовать нельзя: `content`, `service`, `communication`, `e-store`, `utility`.

## Пример

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

$arComponentDescription = [
    'NAME' => Loc::getMessage('COMP_NAME'),
    'DESCRIPTION' => Loc::getMessage('COMP_DESCR'),
    'ICON' => '/images/icon.gif',
    'PATH' => [
        'ID' => 'content',
        'CHILD' => [
            'ID' => 'catalog',
            'NAME' => Loc::getMessage('COMP_PATH_CATALOG'),
        ],
    ],
    'AREA_BUTTONS' => [
        [
            'URL' => "javascript:alert('Это кнопка!!!');",
            'SRC' => '/images/button.jpg',
            'TITLE' => Loc::getMessage('COMP_BUTTON_TITLE'),
        ],
    ],
    'CACHE_PATH' => 'Y',
    'COMPLEX' => 'Y',
];
```

## Антипаттерны

### ❌ Не указан ключ `PATH`

**Почему плохо:** компонент не будет отображаться в визуальном редакторе, хотя на странице через `IncludeComponent` работает.

**Как надо:** всегда заполнять `PATH` с `ID` и `CHILD`, чтобы компонент появился в дереве.

### ❌ Зарезервированные имена первого уровня дерева

**Почему плохо:** `content`, `service`, `communication`, `e-store`, `utility` зарезервированы системой — компонент попадет в чужую или служебную ветку.

**Как надо:** создавать собственную ветку с уникальным `ID`.

### ❌ Описание только на одном языке

**Почему плохо:** в многоязычной установке название и описание компонента не переведутся.

**Как надо:** выводить `NAME` и `DESCRIPTION` через `Loc::getMessage()` с языковыми файлами.

### ❌ `Loc::loadMessages(__FILE__)` в `.description.php`

**Почему плохо:** ядро уже загрузило `lang/<lang>/.description.php`.

**Как надо:** использовать `Loc::getMessage()` напрямую.

## Чек-лист

- [ ] Файл начинается с проверки `B_PROLOG_INCLUDED`?
- [ ] Ключ `PATH` заполнен с `ID` и `CHILD`, чтобы компонент попал в дерево?
- [ ] Для ветки первого уровня не используются зарезервированные имена (`content`, `service` и другие)?
- [ ] `NAME` и `DESCRIPTION` выводятся через `Loc::getMessage()`?
- [ ] `Loc::loadMessages()` в файле не вызывается?

## Связанные разделы

- @docs/framework/components/component-structure.md — структура папки компонента.
- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/framework/components/parameters-php.md — входные параметры компонента.
- @docs/advanced/localization/language-files.md — папки локализации.
