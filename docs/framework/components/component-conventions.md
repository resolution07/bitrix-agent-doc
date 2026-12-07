---
title: "Соглашения по проектированию компонента Bitrix"
description: "Единые правила компонента: защита файлов B_PROLOG_INCLUDED, локализация только через class.php, полный список параметров в .parameters.php, наследование через includeComponentClass и прямой вывод данных в template.php."
ai_summary: "Каждый исполняемый PHP-файл компонента начинают с проверки B_PROLOG_INCLUDED. Loc::loadMessages вызывают только в class.php, остальные языковые файлы загружает ядро. .parameters.php описывает весь список параметров без общих хелперов. Родительский класс подключают только в class.php через CBitrixComponent::includeComponentClass. В файлах шаблона выводят данные напрямую из $arResult, не создают переменные-переименования и не используют статические функции и замыкания (static function, static fn, function, fn), включая callback-и и сортировку. Сырые данные экранируют htmlspecialcharsbx прямо в шаблоне, экранированные копии в result_modifier не создают, подготовленные компонентом значения повторно не экранируют."
tags: [bitrix, components, conventions, b-prolog-included, localization, parameters, inheritance, templates]
---

# Соглашения по проектированию компонента Bitrix

## Описание

Правила ниже задают единый способ создания пользовательских компонентов в `/local/components/`. Они дополняют статьи о структуре, `class.php`, `.parameters.php` и шаблонах.

Приоритет источников: `AGENTS.md` → `SKILL.md` → `docs/`.

## 1. Состав и размещение

Пользовательский компонент размещают в `/local/components/<пространство_имен>/<имя_компонента>/`.

```
/local/components/Vendor/home.banner/
├── .description.php
├── .parameters.php
├── class.php
├── lang/
│   ├── ru/
│   │   ├── .description.php
│   │   ├── .parameters.php
│   │   └── class.php
│   └── en/
│       ├── .description.php
│       ├── .parameters.php
│       └── class.php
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

Новые компоненты делают на `class.php`. `component.php` без класса встречается в системных и устаревших компонентах. Системные компоненты в `/bitrix/components/` не изменяют.

## 2. Защита файлов от прямого доступа

В начале каждого исполняемого PHP-файла компонента ставят проверку:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

Проверка обязательна в:

- `class.php`;
- `component.php`;
- `.description.php`;
- `.parameters.php`;
- `template.php`;
- `result_modifier.php`;
- `component_epilog.php`;
- `section.php`;
- вспомогательных исполняемых PHP-файлах компонента.

Если используют `declare(strict_types=1)`, объявление идет первой инструкцией после `<?php`, затем проверка `B_PROLOG_INCLUDED`.

```php
<?php

declare(strict_types=1);

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

В языковых файлах `lang/**/*.php` проверку не ставят: это массивы `$MESS`, которые подключает только ядро. Включаемые области `bitrix:main.include` также не содержат проверку пролога — для них действует отдельное правило.

Защитная проверка — единственное допустимое место для `die()` в файлах компонента.

### ❌ Файл компонента без `B_PROLOG_INCLUDED`

**Почему плохо:** файл можно открыть напрямую по URL, и он выполнится вне ядра.

**Как надо:** добавлять проверку в начало каждого исполняемого PHP-файла компонента.

## 3. Локализация

`Loc::loadMessages(__FILE__)` вызывают только в `class.php`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

class MyComponent extends CBitrixComponent
{
}
```

Причина: ядро при подключении класса ищет `lang/<lang>/component.php`, а не `lang/<lang>/class.php`. Поэтому языковой файл класса компонент загружает сам.

Во всех остальных стандартных файлах компонента `Loc::loadMessages()` не нужен: ядро загружает языковые файлы автоматически. Подробная карта — в статье `@docs/framework/components/component-language-files.md`.

Кратко:

- `.description.php` → `lang/<lang>/.description.php`;
- `.parameters.php` → `lang/<lang>/.parameters.php`;
- `templates/<шаблон>/.parameters.php` → `lang/<lang>/.parameters.php`;
- `templates/<шаблон>/.description.php` → `lang/<lang>/.description.php`;
- `template.php` → `lang/<lang>/template.php`;
- `component.php` без класса → `lang/<lang>/component.php`.

`result_modifier.php` выполняется после загрузки языкового файла шаблона, своего языкового файла у него нет. `component_epilog.php` автоматически языковой файл не получает: для его фраз используют сообщения из `class.php` или не используют `Loc`.

### ❌ `Loc::loadMessages()` в `.parameters.php` и `template.php`

**Почему плохо:** файл загружается повторно, хотя ядро уже подключило языковой файл.

**Как надо:** вызывать `Loc::getMessage()` напрямую, без `Loc::loadMessages()`.

### ❌ `Loc::loadMessages()` в общем хелпере параметров

**Почему плохо:** общий `parameters_helper.php` скрывает от компонента его собственный список параметров и требует отдельной загрузки языков. Такой хелпер запрещен правилами проектирования компонента.

**Как надо:** каждый дочерний `.parameters.php` содержит полный список параметров и собственные языковые файлы.

## 4. Параметры компонента

Файл `.parameters.php` описывает весь список параметров компонента:

- собственные параметры;
- унаследованные параметры;
- `CACHE_TIME`;
- `CACHE_GROUPS`;
- технические параметры, если они есть.

Нельзя описывать только часть параметров и оставлять остальные «невидимыми» для визуального редактора.

Для каждого параметра указывают:

- `PARENT` — группа параметров;
- `NAME` — подпись через `Loc::getMessage()`;
- `TYPE` — `LIST`, `STRING`, `CHECKBOX`, `CUSTOM`, `FILE`, `COLORPICKER`;
- `DEFAULT` — значение по умолчанию;
- `MULTIPLE`, `SIZE`, `VALUES`, `ADDITIONAL_VALUES`, `REFRESH`, `COLS` — если применимо;
- `HIDDEN => 'Y'` — для внутреннего параметра, который нельзя менять в редакторе.

Пример полного описания дочернего компонента без общего хелпера:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

$arComponentParameters = [
    'GROUPS' => [
        'DATA_SOURCE' => [
            'NAME' => Loc::getMessage('HOME_BANNER_GROUP_DATA_SOURCE'),
            'SORT' => 200,
        ],
    ],
    'PARAMETERS' => [
        'SECTION_CODES' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_SECTION_CODES'),
            'TYPE' => 'LIST',
            'MULTIPLE' => 'Y',
            'SIZE' => 8,
            'VALUES' => $sections,
            'ADDITIONAL_VALUES' => 'Y',
        ],
        'ELEMENT_CODES' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_ELEMENT_CODES'),
            'TYPE' => 'LIST',
            'MULTIPLE' => 'Y',
            'SIZE' => 8,
            'VALUES' => $elements,
            'ADDITIONAL_VALUES' => 'Y',
        ],
        'ELEMENT_LIMIT' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_ELEMENT_LIMIT'),
            'TYPE' => 'STRING',
            'DEFAULT' => '20',
        ],
        'CACHE_TIME' => [
            'DEFAULT' => 3600000,
        ],
        'CACHE_GROUPS' => [
            'PARENT' => 'CACHE_SETTINGS',
            'NAME' => Loc::getMessage('HOME_BANNER_CACHE_GROUPS'),
            'TYPE' => 'CHECKBOX',
            'DEFAULT' => 'Y',
        ],
    ],
];
```

### ❌ `require` общего `parameters_helper.php`

```php
require __DIR__ . '/../main.list/parameters_helper.php';
```

**Почему плохо:** дочерний компонент теряет собственный список параметров, зависит от внутренней структуры другого компонента и нарушает правило «каждый `.parameters.php` описывает все параметры сам».

**Как надо:** перенести полный список параметров в `.parameters.php` дочернего компонента.

## 5. Наследование компонентов

Наследование оформляют только в `class.php` через штатный метод ядра:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

CBitrixComponent::includeComponentClass('vendor:main.list');

class HomeBannerComponent extends MainListComponent
{
}
```

`CBitrixComponent::includeComponentClass()` сам разрешает путь компонента и подключает его `class.php` через `include_once`. Относительные пути и ручное подключение файлов родителя не нужны.

Правила:

- родительский класс подключают только в `class.php`;
- в `template.php`, `result_modifier.php`, `component_epilog.php`, `section.php`, `.parameters.php` и `.description.php` родительский класс не подключают;
- дочерний компонент переопределяет только то, что действительно отличается: источник данных, параметры, шаблон;
- дочерний `.parameters.php` содержит полный список параметров, а не подключает хелпер родителя.

### ❌ `require_once` класса родителя

```php
require_once __DIR__ . '/../main.list/class.php';
```

**Почему плохо:** ручной путь обходит карту классов компонентов, ломается при переносе и может привести к повторному объявлению класса.

**Как надо:** `CBitrixComponent::includeComponentClass('vendor:main.list')`.

### ❌ Подключение родительского класса в шаблоне

**Почему плохо:** шаблон получает класс компонента и начинает управлять логикой, которая должна оставаться в `class.php`.

**Как надо:** в `template.php` работать с `$arResult` и `$arParams`, которые уже подготовил компонент.

`require` и `include` в `template.php` допустимы только для общих или повторяющихся блоков верстки. Подключать так классы компонентов и родительские классы нельзя.

## 6. Шаблон `template.php`

`template.php` только выводит данные. Изменение `$arResult`, группировка, фильтрация и подготовка структур выполняются в `result_modifier.php`.

### Прямой вывод без лишних переменных

По умолчанию данные выводят напрямую:

```php
<h1><?= htmlspecialcharsbx($arResult['NAME']) ?></h1>
```

Не создают переменные только для переименования:

```php
<?php
$name = $arResult['NAME'];
?>
<h1><?= htmlspecialcharsbx($name) ?></h1>
```

**Почему плохо:** лишняя переменная занимает память и скрывает источник данных. При большом количестве ключей это превращается в копирование всего `$arResult`.

Локальные переменные в `template.php` допустимы, когда они действительно нужны:

- счётчики и накопители;
- буферные строки;
- вычисленные значения, которые используются несколько раз;
- часто повторяющиеся глубокие ключи, если без переменной страдает читаемость.

Петлевые переменные `foreach` под запрет не попадают.

### Контракт данных и экранирование

- `class.php` и `result_modifier.php` возвращают сырые данные и не создают «безопасные копии» через `htmlspecialcharsbx()` без необходимости.
- Шаблон экранирует сырые значения прямо при выводе. Это дешевле, чем заранее готовить экранированные копии.
- Если компонент осознанно возвращает готовый HTML или уже экранированное значение, повторно его не экранируют.
- HTML по назначению (`DETAIL_TEXT` при `DESCRIPTION_TYPE=html`) не экранируют.
- У системных компонентов контракт проверяют по `component.php` или шаблону: часть компонентов возвращает уже экранированные поля, часть — сырые.

### Остальные правила шаблона

- не изменять `$arResult` в `template.php`;
- не выполнять запросы и бизнес-расчеты;
- не вызывать `Loc::loadMessages()`;
- не использовать альтернативный синтаксис `foreach (...): ... endforeach;` и `if (...): ... endif;`;
- не создавать статические функции и замыкания (`static function`, `static fn`, `function`, `fn`) — ни для вывода, ни для callback-ов, сортировки или подготовки; правило действует для всех файлов шаблона: `template.php`, `section.php`, `result_modifier.php`, `component_epilog.php`; подготовку выполняют обычными циклами и `array_multisort` в `result_modifier.php`;
- экранировать сырые динамические данные через `htmlspecialcharsbx()` прямо в шаблоне; если компонент уже вернул HTML или экранированное значение, повторно не экранировать;
- не подключать классы и родительские компоненты через `require`/`include`;
- для общих или повторяющихся блоков верстки `require`/`include` допустим.

## 7. Кеширование

- использовать `startResultCache()`, `setResultCacheKeys()` и `abortResultCache()`;
- включать в ключ кеша параметры, сайт, язык и группы пользователя, если это нужно;
- для инфоблоков регистрировать тег `iblock_id_<ID>`;
- не кешировать персональные данные без `USER_ID` в ключе;
- вызывать `includeComponentTemplate()` только после успешного формирования результата.

## 8. JavaScript компонента

Клиентскую часть компонента оформляют отдельно от PHP:

- `script.js` в папке шаблона — IIFE, `'use strict'`, `BX.namespace()`, класс или объект `BX.Project.*`;
- `template.php` — только bootstrap через `BX.ready()` и `Json::encode($config)`;
- `component_epilog.php` — только исключение, когда конфигурацию нужно пересчитать после кеша;
- JS-логику в `component_epilog.php` и inline-скрипты в `template.php` не размещают.

Bitrix сам подключает `script.js` из папки шаблона. Вручную через `<script src>` его не подключают.

Подробно — в статье `@docs/framework/components/component-javascript.md`.

## Чек-лист

- [ ] Компонент расположен в `/local/components/<namespace>/<name>/`.
- [ ] Новый компонент использует `class.php`.
- [ ] `class.php`, `.parameters.php`, `.description.php`, `template.php`, `result_modifier.php`, `component_epilog.php` и `section.php` начинаются с `B_PROLOG_INCLUDED`.
- [ ] В `lang/**/*.php` нет проверки `B_PROLOG_INCLUDED`.
- [ ] `Loc::loadMessages(__FILE__)` есть только в `class.php`.
- [ ] В `.parameters.php` и `template.php` нет `Loc::loadMessages()`.
- [ ] `.parameters.php` содержит полный список параметров, включая `CACHE_TIME` и `CACHE_GROUPS`.
- [ ] Дочерний `.parameters.php` не подключает `parameters_helper.php`.
- [ ] Родительский класс подключается только в `class.php` через `CBitrixComponent::includeComponentClass()`.
- [ ] В `class.php` нет `require_once` с относительным путем к классу родителя.
- [ ] В `template.php` данные выводятся напрямую из `$arResult`, без переменных-переименований.
- [ ] В `template.php` нет изменения `$arResult`, запросов и бизнес-логики.
- [ ] В файлах шаблона (`template.php`, `section.php`, `result_modifier.php`, `component_epilog.php`) нет статических функций и замыканий (`static function`, `static fn`, `function`, `fn`), включая callback-и и сортировку.
- [ ] Сырые динамические данные экранированы `htmlspecialcharsbx()` прямо в шаблоне.
- [ ] В `result_modifier.php` и `class.php` нет экранированных копий данных только ради вывода.
- [ ] Уже подготовленные компонентом значения не экранированы повторно.
- [ ] JS-код лежит в `script.js`, а не в `template.php` или `component_epilog.php`.
- [ ] Инициализация JS выполняется через `BX.ready()` и `Json::encode()` в `template.php`, кроме документированного исключения.

## Связанные разделы

- @docs/framework/components/component-javascript.md — JS часть компонента.
- @docs/framework/components/component-structure.md — состав папки компонента.
- @docs/framework/components/class-php.md — логика компонента.
- @docs/framework/components/parameters-php.md — полный список параметров.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/cms-basics/site-templates/template-conventions.md — правила шаблонов сайта и компонентов.
