---
title: "Соглашения по шаблонам: Asset, Loc, включаемые области и result_modifier"
description: "Универсальные правила оформления шаблонов сайта и компонентов Bitrix Framework: подключение ресурсов, локализация, экранирование, включаемые области, result_modifier и шаблоны меню."
ai_summary: "Ресурсы подключают через Bitrix\\Main\\Page\\Asset, языковые фразы выводят напрямую через Loc::getMessage, сырые динамические данные экранируют htmlspecialcharsbx прямо в шаблоне, экранированные копии в result_modifier не создают, а уже подготовленные компонентом значения повторно не экранируют. Каждую включаемую область подключают отдельным вызовом bitrix:main.include; в файлах include-областей нет проверки B_PROLOG_INCLUDED. В шаблонах компонентов нет Loc::loadMessages. В файлах шаблона запрещены статические функции и замыкания (static function, static fn, function, fn), включая callback-и и сортировку, а также переменные-переименования: данные выводят напрямую из $arResult. Изменение $arResult и подготовку переносят в result_modifier.php."
tags: [bitrix, template, asset, localization, include, result-modifier, menu, conventions]
---

# Соглашения по шаблонам: Asset, Loc, включаемые области и result_modifier

## Описание

Правила ниже задают единый стиль шаблонов сайта и компонентов. Они применяются к `header.php`, `footer.php`, шаблонам компонентов, включаемым областям и файлам меню.

Приоритет источников: `AGENTS.md` → `SKILL.md` → `docs/`.

## Границы

- Покрывает: подключение CSS и JS через `Asset`, `Loc::getMessage()`, экранирование `htmlspecialcharsbx()`, включаемые области `bitrix:main.include`, `result_modifier.php`, шаблоны меню и `main.site.selector`.
- Не покрывает: структуру шаблона сайта, выбор места хранения CSS и оптимизацию ресурсов.
- Смежное — `@docs/cms-basics/site-templates/overview-and-structure.md`, `@docs/cms-basics/styles/connect-and-optimize.md`.

## Как выбрать

- Значение пришло сырым из компонента — экранировать `htmlspecialcharsbx()` в шаблоне.
- Компонент вернул готовый HTML или экранированное значение — не экранировать повторно.
- Нужно изменить `$arResult` — `result_modifier.php`, а не `template.php`.

## 1. Подключение CSS и JavaScript

Стили и скрипты подключают только через `Bitrix\Main\Page\Asset`.

```php
use Bitrix\Main\Page\Asset;

Asset::getInstance()->addCss(SITE_TEMPLATE_PATH . '/css/global.css');
Asset::getInstance()->addJs(SITE_TEMPLATE_PATH . '/js/global.js');
```

Если скрипт добавляется в `header.php`, он выводится в `<head>` через `ShowHead()`. Инициализацию, которой нужен DOM, оборачивают в `DOMContentLoaded`.

Для компонента `script.js` из папки шаблона Bitrix подключает автоматически через `AddHeadScript()`. Вручную через `<script src>` его не подключают. Инициализацию класса выполняют в `template.php` через `BX.ready()` и `Json::encode()`. Подробно — в статье `@docs/framework/components/component-javascript.md`.

```js
function initSite() {
    initMenu();
    initIcons();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initSite, { once: true });
} else {
    initSite();
}
```

Если CSS собирается в `/bitrix/cache/css/`, пути `url(...)` должны быть абсолютными или пересчитанными под новое расположение файла.

### ❌ Плохо

```html
<link rel="stylesheet" href="/local/templates/main/css/global.css">
<script src="/local/templates/main/js/global.js"></script>
```

**Почему плохо:** прямые теги дублируют ресурсы, нарушают порядок подключения и конфликтуют с оптимизацией ядра.

**Как надо:** использовать `Asset::getInstance()->addCss()` и `Asset::getInstance()->addJs()`.

## 2. Локализация

Языковые файлы подключают через `Loc::loadMessages(__FILE__)`, а фразы выводят напрямую через `Loc::getMessage()` в месте вывода.

```php
<?php

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

?>

<div><?= Loc::getMessage('MAIN_TEMPLATE_FOOTER_ORGANIZATION') ?></div>

<div>
    <?= Loc::getMessage('MAIN_TEMPLATE_FOOTER_COPYRIGHT', ['#YEAR#' => $currentYear]) ?>
</div>
```

Это правило действует для `header.php`, `footer.php` и других файлов шаблона сайта. В шаблонах компонентов `Loc::loadMessages()` не вызывают: ядро загружает `lang/<lang>/template.php` автоматически. Подробнее — в статье `@docs/framework/components/component-language-files.md`.

Не создают вспомогательные функции вида `$getMessage()`, не сохраняют фразы в промежуточные переменные и не оборачивают `Loc::getMessage()` в `htmlspecialcharsbx()`: языковые файлы — доверенный источник, а сообщение может содержать HTML или плейсхолдеры.

Язык сайта должен соответствовать его версии. Для англоязычного сайта `LANGUAGE_ID` меняют через API:

```php
$siteObject = new CSite();
$siteObject->Update('s2', ['LANGUAGE_ID' => 'en']);
```

После смены языка сайта очищают кеш компонентов, которые могли запомнить `LANG`/`NAME`.

### ❌ Плохо

```php
$copyright = htmlspecialcharsbx(
    (string)Loc::getMessage('MAIN_TEMPLATE_FOOTER_COPYRIGHT'),
    ENT_COMPAT,
    false
);
```

**Почему плохо:** появляется лишняя переменная, теряется единый способ вывода и экранируется доверенный HTML из языкового файла.

**Как надо:** выводить `Loc::getMessage()` напрямую в разметке.

## 3. Экранирование динамических данных

`htmlspecialcharsbx()` используют прямо в шаблоне при выводе. Не создают «безопасные копии» в `result_modifier.php` или `class.php`: это лишняя подготовка, память и дублирование данных.

Правило одного экранирования: значение экранируют один раз на том слое, который знает контекст вывода.

- Сырое значение экранирует шаблон через `htmlspecialcharsbx()`.
- Если компонент уже вернул готовый HTML или экранированное значение, повторно его не экранируют.
- Если компонент вернул HTML по назначению (например, `DETAIL_TEXT` при `DESCRIPTION_TYPE=html`), его не экранируют. Очистка таких данных выполняется на входе или редактором.
- У системных компонентов контракт проверяют по `component.php` или шаблону: `system.auth.form` возвращает часть полей уже экранированными, а `news.list` отдает сырые `NAME` и `TEXT`.

```php
// Сырое значение: шаблон экранирует при выводе
<a href="<?= htmlspecialcharsbx($item['LINK']) ?>">
    <?= htmlspecialcharsbx($item['TEXT'], ENT_COMPAT, false) ?>
</a>

// Компонент уже вернул готовый HTML: повторно не экранируем
<?= $arResult['DETAIL_TEXT'] ?>
```

- для текста достаточно `ENT_COMPAT`;
- для значений в одинарных кавычках передают `ENT_QUOTES`;
- `Loc::getMessage()` повторно не экранируют;
- URL из меню и других сырых источников экранируют всегда;
- в шаблонах проекта не используют `Bitrix\Main\Text\HtmlFilter` — применяют `htmlspecialcharsbx()`, который всегда доступен.

### ❌ Плохо

```php
<a href="<?= $item['LINK'] ?>"><?= $item['TEXT'] ?></a>
```

**Почему плохо:** это XSS и повреждение разметки, если компонент вернул сырые данные.

**Как надо:** `htmlspecialcharsbx()` для ссылки и текста прямо в шаблоне.

### ❌ Экранирование в `result_modifier.php`

```php
// result_modifier.php
$arResult['NAME_SAFE'] = htmlspecialcharsbx($arResult['NAME']);
```

**Почему плохо:** создается лишняя копия данных, тратится память, а шаблон все равно зависит от того, подготовлено значение или нет.

**Как надо:** хранить сырое значение и экранировать его при выводе в `template.php`.

### ❌ Двойное экранирование

```php
<?= htmlspecialcharsbx($arResult['FORM_TITLE']) ?>
```

**Почему плохо:** `system.auth.form` и некоторые другие компоненты уже возвращают подготовленные значения. Повторное экранирование выводит `&amp;amp;` вместо `&` и ломает текст.

**Как надо:** проверить контракт компонента. Если значение уже экранировано или является готовым HTML, выводить его без `htmlspecialcharsbx()`.

## 4. Включаемые области

Каждую область подключают отдельным вызовом `bitrix:main.include` в том месте шаблона, где она выводится. Обёртки-замыкания и функции вида `$includeArea()` не используют.

```php
$APPLICATION->IncludeComponent(
    'bitrix:main.include',
    '',
    [
        'AREA_FILE_SHOW' => 'file',
        'PATH' => SITE_DIR . 'include/footer/contacts.php',
    ]
);
```

Правила:

- `PATH` указывают от корня сайта;
- для мультиязычности путь строят через `SITE_DIR`;
- файлы областей хранят в `/include/` и `/en/include/`;
- в файлах включаемых областей **не используют** проверку `B_PROLOG_INCLUDED` и `die()` — она мешает редактированию через визуальный редактор;
- проверку пролога оставляют в файлах меню и других исполняемых файлах, но не в include-областях.

### ❌ Плохо

```php
$includeArea = static function (string $path) use ($APPLICATION): void {
    $APPLICATION->IncludeComponent('bitrix:main.include', '', [
        'AREA_FILE_SHOW' => 'file',
        'PATH' => $path,
    ]);
};
```

**Почему плохо:** скрывает точки подключения, усложняет чтение шаблона и мешает точечно менять параметры области.

**Как надо:** отдельный вызов `bitrix:main.include` на каждую область.

### ❌ Плохо

```php
<?php
if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) {
    die();
}
?>
<div>Контакты</div>
```

**Почему плохо:** файл перестаёт быть обычной включаемой областью и редактируется только как PHP.

**Как надо:** хранить в include-файле чистую HTML-разметку без пролога.

## 5. Шаблоны компонентов

`template.php` только выводит данные. Изменение `$arResult`, группировка, фильтрация и подготовка структур выполняются в `result_modifier.php`.

```text
components/bitrix/menu/footer/
├── result_modifier.php
├── template.php
└── lang/
    ├── ru/template.php
    └── en/template.php
```

```php
// result_modifier.php
$arResult['GROUPS'] = $groups;
$arResult['LINKS'] = $links;
```

```php
// template.php
foreach ($arResult['GROUPS'] as $group) {
    // только вывод
}
```

### Защита шаблона

В начале `template.php`, `result_modifier.php` и `component_epilog.php` ставят проверку:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

### Прямой вывод без лишних переменных

По умолчанию данные выводят напрямую из `$arResult`:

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

В файлах шаблона:

- не создают статические функции и замыкания (`static function`, `static fn`, `function`, `fn`) — ни для вывода, ни для callback-ов, сортировки или подготовки; правило действует для всех файлов шаблона: `template.php`, `section.php`, `result_modifier.php`, `component_epilog.php`; подготовку выполняют обычными циклами и `array_multisort` в `result_modifier.php`;
- не используют альтернативный синтаксис `foreach (...): ... endforeach;` и `if (...): ... endif;`;
- применяют обычные блоки `{}`;
- не меняют `$arResult`;
- не выполняют запросы и не считают бизнес-данные;
- не вызывают `Loc::loadMessages()` — языковой файл шаблона загружает ядро;
- не подключают классы и родительские компоненты через `require`/`include`.

`require` и `include` в `template.php` допустимы только для общих или повторяющихся блоков верстки.

### ❌ Плохо

```php
$renderLink = static function (array $item): string {
    return '<a href="' . $item['LINK'] . '">' . $item['TEXT'] . '</a>';
};
```

**Почему плохо:** разметка прячется в функцию, теряется экранирование, шаблон сложнее читать.

**Как надо:** выводить ссылку в цикле напрямую с `htmlspecialcharsbx()`.

### ❌ Плохо

```php
$APPLICATION->AddBufferContent(static function () use ($APPLICATION) {
    $APPLICATION->SetPageProperty('NOT_SHOW_NAV_CHAIN', 'N');
    return '';
});

$errors = array_map(static fn($message) => trim(strip_tags($message)), $errors);

usort(
    $items,
    static fn(array $a, array $b): int => $a['SORT'] <=> $b['SORT']
);
```

**Почему плохо:** `static function` и `static fn` — это замыкания. Они скрывают логику и разметку, выбиваются из стиля шаблонов и затрудняют чтение. Запрет действует не только на функции вывода, но и на callback-и, сортировку, `array_map` и подготовку внутри шаблона.

**Как надо:** подготовку и сортировку выполнять в `result_modifier.php`, а в `template.php` оставлять только вывод. Для callback-ов ядра использовать именованные callable-массивы, например `[$APPLICATION, 'SetPageProperty']`, а не замыкание.

### ❌ Плохо

```php
<?php foreach ($items as $item): ?>
    <li><?= $item['TEXT'] ?></li>
<?php endforeach; ?>
```

**Почему плохо:** смешиваются стили, альтернативный синтаксис хуже читается и чаще ломается при вложенных условиях.

**Как надо:** использовать `foreach (...) { ... }` и `if (...) { ... }`.

### ❌ Плохо

```php
<?php
$name = $arResult['NAME'];
$items = $arResult['ITEMS'];
?>
<h1><?= htmlspecialcharsbx($name) ?></h1>
```

**Почему плохо:** переменные созданы только для переименования, память расходуется впустую, источник данных неочевиден.

**Как надо:** выводить `$arResult['NAME']` и `$arResult['ITEMS']` напрямую. Локальные переменные оставлять только для счётчиков, буферов и вычисляемых значений.

### ❌ Плохо

```php
<?php
Loc::loadMessages(__FILE__);
?>
```

**Почему плохо:** для шаблона компонента ядро уже загрузило `lang/<lang>/template.php`.

**Как надо:** использовать `Loc::getMessage()` без `Loc::loadMessages()`.

## 6. Шаблоны меню

Шаблон меню получает `$arResult` с полями `TEXT`, `LINK`, `SELECTED`, `PERMISSION`, `DEPTH_LEVEL`, `IS_PARENT`, `PARAMS`.

Правила:

- `TEXT`, `LINK` и `PARAMS` экранируют;
- ссылка родительского пункта для дочернего меню должна заканчиваться `/`;
- тип меню выбирают по смыслу, а не по месту вывода;
- если один и тот же пункт в разных меню должен иметь разную вложенность, используют разные дочерние типы (`left`, `submenu`);
- типы меню регистрируют через `SetMenuTypes()` или в настройках модуля «Управление структурой»;
- группировку пунктов для колонок и секций выполняют в `result_modifier.php`.

### ❌ Плохо

Использовать один дочерний тип `left` для шапки, мобильного меню и подвала, если в подвале часть пунктов должна быть плоской.

**Почему плохо:** пункт, у которого есть `.left.menu.php`, автоматически становится группой и в подвале.

**Как надо:** для разных контекстов завести отдельный тип, например `submenu`, и хранить дочерние пункты в `.submenu.menu.php`.

## 7. Шаблон `main.site.selector`

Данные берут из `$arResult['SITES']`: `LID`, `NAME`, `LANG`, `DIR`, `DOMAINS`, `CURRENT`.

Ссылку собирают как в штатных шаблонах: `DOMAINS` + `DIR`. Не определяют язык по `HTTP_HOST`, имени папки или другим эвристикам.

```php
$domains = $arSite['DOMAINS'];
$domain = is_array($domains)
    ? trim((string)($domains[0] ?? ''))
    : trim((string)$domains);

$href = $domain !== ''
    ? (CMain::IsHTTPS() ? 'https://' : 'http://') . $domain . $arSite['DIR']
    : $arSite['DIR'];
```

Для переключателя языков кеш компонента отключают (`CACHE_TYPE => 'N'`) или очищают после изменения языка сайта, иначе `LANG`/`NAME` останутся старыми.

### ❌ Плохо

```php
$isEnglish = str_contains(strtolower((string)$_SERVER['HTTP_HOST']), 'en');
```

**Почему плохо:** язык сайта не определяется по домену или папке в шаблоне; это данные конфигурации сайта.

**Как надо:** использовать `$arSite['LANG']` и `$arSite['DIR']` из `$arResult`.

## Чек-лист

- [ ] CSS и JS подключены через `Asset`.
- [ ] Скрипт в `<head>` инициализируется по `DOMContentLoaded`.
- [ ] Языковые фразы выводятся напрямую через `Loc::getMessage()`.
- [ ] В шаблонах компонентов нет `Loc::loadMessages()`.
- [ ] `LANGUAGE_ID` сайта соответствует языковой версии.
- [ ] Сырые динамические данные экранированы `htmlspecialcharsbx()` прямо в шаблоне.
- [ ] В `result_modifier.php` и `class.php` нет экранированных копий данных только ради вывода.
- [ ] Уже подготовленные компонентом значения не экранированы повторно.
- [ ] Каждая включаемая область подключена отдельным `bitrix:main.include`.
- [ ] В include-файлах нет `B_PROLOG_INCLUDED`/`die()`.
- [ ] `template.php`, `result_modifier.php` и `component_epilog.php` начинаются с `B_PROLOG_INCLUDED`.
- [ ] Изменение `$arResult` находится в `result_modifier.php`.
- [ ] В файлах шаблона (`template.php`, `section.php`, `result_modifier.php`, `component_epilog.php`) нет статических функций, замыканий и стрелочных функций (`static function`, `static fn`, `function`, `fn`), включая callback-и и сортировку.
- [ ] В `template.php` нет альтернативного синтаксиса `foreach (...): ... endforeach;` и `if (...): ... endif;`.
- [ ] В `template.php` нет переменных-переименований, данные выводятся напрямую из `$arResult`.
- [ ] `require`/`include` в `template.php` используются только для блоков верстки.
- [ ] Для разных меню используются разные дочерние типы.
- [ ] Шаблон `main.site.selector` использует поля `$arResult`, а не эвристики по хосту.

## Связанные разделы

- @docs/framework/components/component-conventions.md — единые правила проектирования компонента.
- @docs/framework/components/component-javascript.md — JS часть компонента.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/cms-basics/site-templates/overview-and-structure.md — структура шаблона сайта.
- @docs/cms-basics/styles/connect-and-optimize.md — подключение CSS через Asset.
- @docs/get-started/customization/tools.md — Asset для CSS и JS.
- @docs/cms-basics/includes/overview.md — параметры включаемых областей.
- @docs/cms-basics/includes/placement-and-editing.md — размещение и редактирование областей.
- @docs/cms-basics/menu/templates.md — шаблоны меню.
- @docs/advanced/multisite/site-operations.md — переключатель сайтов.
