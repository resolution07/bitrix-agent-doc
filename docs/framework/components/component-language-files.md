---
title: "Языковые файлы компонента: что загружает ядро"
description: "Карта языковых файлов компонента Bitrix: class.php, .parameters.php, .description.php, template.php, result_modifier.php и component_epilog.php. Когда нужен Loc::loadMessages, а когда ядро загружает переводы само."
ai_summary: "Loc::loadMessages(__FILE__) вызывают только в class.php, потому что ядро для класса ищет lang/<lang>/component.php, а не class.php. Для .description.php и .parameters.php ядро подключает одноименные файлы из lang. Для template.php ядро загружает lang/<lang>/template.php до result_modifier.php. component_epilog.php автоматически переводы не получает."
tags: [bitrix, components, localization, loc, lang, class-php, template]
---

# Языковые файлы компонента: что загружает ядро

## Описание

Языковые файлы компонента лежат в `lang/<код языка>/` и содержат массив `$MESS`. Имя файла должно совпадать с именем исполняемого файла, для которого он предназначен.

```text
/local/components/Vendor/home.banner/
├── class.php
├── .parameters.php
├── .description.php
├── lang/
│   ├── ru/
│   │   ├── class.php
│   │   ├── .parameters.php
│   │   └── .description.php
│   └── en/
│       ├── class.php
│       ├── .parameters.php
│       └── .description.php
└── templates/
    └── .default/
        ├── template.php
        ├── result_modifier.php
        ├── component_epilog.php
        └── lang/
            ├── ru/
            │   └── template.php
            └── en/
                └── template.php
```

Большинство языковых файлов компонента ядро загружает автоматически. Вручную загружать нужно только языковой файл класса.

## Границы

- Покрывает: какие языковые файлы компонента загружает ядро, когда нужен `Loc::loadMessages()`, правила для `template.php`, `result_modifier.php` и `component_epilog.php`.
- Не покрывает: общие правила компонента и наследование.
- Смежное — `@docs/framework/components/class-php.md` — `class.php`; `@docs/framework/components/parameters-php.md` — параметры.

## Как выбрать

- Если фразы используются в `class.php` — `Loc::loadMessages(__FILE__)`.
- Если фразы в шаблоне или `result_modifier.php` — хранить их в `lang/<lang>/template.php`.
- Если фразы нужны в `component_epilog.php` — брать их из `lang/<lang>/class.php`.

## Правило

`Loc::loadMessages(__FILE__)` вызывают **только в `class.php`**.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

class HomeBannerComponent extends MainListComponent
{
}
```

В `.parameters.php`, `.description.php`, `template.php` и `result_modifier.php` вызов `Loc::loadMessages()` не нужен.

## Кто загружает языковой файл

| Файл компонента | Языковой файл | Загрузка |
|---|---|---|
| `class.php` | `lang/<lang>/class.php` | Вручную через `Loc::loadMessages(__FILE__)` |
| `component.php` без класса | `lang/<lang>/component.php` | Автоматически перед выполнением |
| `.parameters.php` | `lang/<lang>/.parameters.php` | Автоматически перед include |
| `.description.php` | `lang/<lang>/.description.php` | Автоматически перед include |
| `templates/<шаблон>/.parameters.php` | `lang/<lang>/.parameters.php` | Автоматически перед include |
| `templates/<шаблон>/.description.php` | `lang/<lang>/.description.php` | Автоматически перед include |
| `template.php` | `lang/<lang>/template.php` | Автоматически перед выводом шаблона |
| `result_modifier.php` | своего файла нет | Выполняется после загрузки языкового файла шаблона |
| `component_epilog.php` | своего файла нет | Автоматически не загружается |

### Почему `class.php` загружает языковой файл сам

При подключении класса компонента ядро вызывает `onIncludeComponentLang()` → `includeComponentLang()`.

`includeComponentLang()` по умолчанию ищет `lang/<lang>/component.php`, а не `lang/<lang>/class.php`. Поэтому языковой файл класса компонент загружает явно.

### `.parameters.php` и `.description.php`

Перед подключением этих файлов ядро вызывает `CComponentUtil::__IncludeLang()` и загружает `lang/<lang>/.parameters.php` или `lang/<lang>/.description.php`.

Поэтому в них достаточно сразу использовать `Loc::getMessage()`:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

$arComponentParameters = [
    'PARAMETERS' => [
        'ELEMENT_LIMIT' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_ELEMENT_LIMIT'),
            'TYPE' => 'STRING',
            'DEFAULT' => '20',
        ],
    ],
];
```

### `template.php`

Перед выводом шаблона ядро вызывает `CBitrixComponentTemplate::IncludeLangFile()` и загружает `lang/<lang>/template.php`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

?>

<h2><?= Loc::getMessage('HOME_BANNER_TITLE') ?></h2>
```

`Loc::loadMessages()` в шаблоне не нужен.

### `result_modifier.php`

`result_modifier.php` выполняется после загрузки языкового файла шаблона. Своего языкового файла `lang/<lang>/result_modifier.php` ядро не ищет.

Если `result_modifier.php` использует `Loc::getMessage()`, фразы размещают в `lang/<lang>/template.php`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

$arResult['TITLE'] = Loc::getMessage('HOME_BANNER_TITLE');
```

### `component_epilog.php`

`component_epilog.php` ядро подключает без загрузки языкового файла. При кешированном результате шаблон может не выполняться, поэтому нельзя рассчитывать на `lang/<lang>/template.php`.

Для epilog:

- используют фразы из `class.php`, потому что класс загружается в каждом запросе;
- или не используют `Loc`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

$title = Loc::getMessage('HOME_BANNER_TITLE_FROM_CLASS_LANG');
```

### `component.php` без класса

Для компонента без класса ядро автоматически загружает `lang/<lang>/component.php` перед выполнением. `Loc::loadMessages()` в `component.php` не нужен.

## Общие хелперы и нестандартные файлы

Общий `parameters_helper.php`, который подключается из `.parameters.php`, запрещен правилами проектирования компонента. Каждый дочерний `.parameters.php` содержит полный список параметров и собственные языковые файлы.

Если в проекте все же есть вспомогательный файл, который ядро не знает и который использует собственные `Loc::getMessage()`, языковой файл загружается явно внутри этого хелпера. Это исключение, а не общее правило.

## Антипаттерны

### ❌ `Loc::loadMessages(__FILE__)` в `.parameters.php`

**Почему плохо:** ядро уже загрузило `lang/<lang>/.parameters.php`, повторная загрузка не нужна.

**Как надо:** использовать `Loc::getMessage()` напрямую.

### ❌ `Loc::loadMessages(__FILE__)` в `template.php`

**Почему плохо:** ядро загружает `lang/<lang>/template.php` перед выводом шаблона.

**Как надо:** вызывать `Loc::getMessage()` без `Loc::loadMessages()`.

### ❌ `Loc::loadMessages(__FILE__)` в `result_modifier.php`

**Почему плохо:** у `result_modifier.php` нет собственного языкового файла, а языковой файл шаблона уже загружен.

**Как надо:** хранить фразы в `lang/<lang>/template.php`.

### ❌ Фразы `component_epilog.php` в `lang/<lang>/template.php`

**Почему плохо:** при кешированном результате шаблон может не выполняться, и языковой файл шаблона не загрузится.

**Как надо:** использовать фразы из `lang/<lang>/class.php` или не использовать `Loc` в epilog.

### ❌ Общий `parameters_helper.php` с `Loc::loadMessages()`

**Почему плохо:** дочерний компонент теряет собственный список параметров, а языковая загрузка становится неочевидной.

**Как надо:** полный `.parameters.php` и собственные языковые файлы в каждом дочернем компоненте.

## Чек-лист

- [ ] `Loc::loadMessages(__FILE__)` есть только в `class.php`?
- [ ] В `.parameters.php`, `.description.php` и `template.php` нет `Loc::loadMessages()`?
- [ ] Фразы `result_modifier.php` размещены в `lang/<lang>/template.php`?
- [ ] `component_epilog.php` не зависит от языкового файла шаблона?
- [ ] Имя языкового файла совпадает с именем исполняемого файла?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/class-php.md — логика компонента.
- @docs/framework/components/parameters-php.md — параметры компонента.
- @docs/advanced/localization/language-files.md — общие языковые файлы и класс `Loc`.
