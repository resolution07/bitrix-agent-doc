---
title: "Подключение и оптимизация CSS и JS"
description: "Методы Asset::addCss и Asset::addJs, вывод через ShowHead, инициализация по DOMContentLoaded, объединение и gzip-сжатие CSS, диагностика устаревших стилей и типовые ошибки подключения."
ai_summary: "Отдельный CSS подключают через Asset::getInstance()->addCss($path), JS — через Asset::getInstance()->addJs($path); второй аргумент true добавляет файл в набор шаблона. Выводит файлы ShowHead() в header.php. Скрипт из head инициализируют по DOMContentLoaded. Оптимизация объединяет CSS в /bitrix/cache/css/ и сжимает gzip; при старых стилях объединение временно отключают и чистят кеш."
tags: [bitrix, styles, asset, addcss, showhead, css-optimization]
---

# Подключение и оптимизация CSS

## Описание

Ручное подключение используют, когда CSS-файл не принадлежит шаблону компонента или JS-расширению, но нужен на конкретной странице.

```php
<?php
use Bitrix\Main\Page\Asset;

Asset::getInstance()->addCss(SITE_TEMPLATE_PATH . '/styles/page.css');
Asset::getInstance()->addJs(SITE_TEMPLATE_PATH . '/js/script.js');
```

`addCss()` и `addJs()` добавляют файл в один из наборов ресурсов: в `header.php` и `footer.php` шаблона — в набор шаблона, на странице и в компонентах рабочей области — в набор страницы. Параметры: `$path` — путь к файлу, `$additional` — признак добавления в набор шаблона (по умолчанию `false`; при `true` файл попадает в набор шаблона после `styles.css` и `template_styles.css`). Метод возвращает `true`, если файл добавлен, и `false`, если путь пустой.

Подключенные файлы выводит `$APPLICATION->ShowHead()` в `header.php` внутри `<head>`. Если скрипт из `<head>` обращается к DOM, инициализацию оборачивают в `DOMContentLoaded`:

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

Прямые `<link rel="stylesheet">` и `<script src="...">` в шаблоне не используют: они конфликтуют с оптимизацией и порядком подключения ресурсов ядра.

## Границы

- Покрывает: `Asset::getInstance()->addCss()` и `addJs()`, вывод через `ShowHead()`, инициализацию по `DOMContentLoaded`, объединение CSS в `/bitrix/cache/css/`, gzip-сжатие.
- Не покрывает: выбор места хранения CSS, стили шаблонов компонентов и JS-расширений.
- Смежное — `@docs/cms-basics/styles/css-placement.md`, `@docs/cms-basics/styles/component-and-extension.md`.

## Как выбрать

- Файл нужен на одной странице — `addCss()` в коде этой страницы.
- Файл должен попасть в набор шаблона — второй аргумент `true` у `addCss()`.
- Нужны JS и его CSS из модуля — `\Bitrix\Main\UI\Extension::load($name)`.

## Параметры

- `Asset::getInstance()->addCss($path)` — точечное подключение файла.
- `Asset::getInstance()->addCss($path, true)` — файл в набор шаблона.
- `\Bitrix\Main\UI\Extension::load($name)` — JS-расширение и его CSS из `config.php`.

Объединение и сжатие включают в *Настройки > Настройки продукта > Настройки модулей > Главный модуль*. Оптимизация работает, если модуль `main` использует `optimize_css_files`, страница открыта не в административном разделе, запрос не Ajax и `disableOptimizeCss()` не отключил оптимизацию. Результат сборки хранится в `/bitrix/cache/css/<SITE_ID>/<идентификатор_шаблона>/`.

## Пример

```php
<head>
    <?php $APPLICATION->ShowHead(); ?>
</head>
```

## Антипаттерны

### ❌ Прямые теги `<link>` и `<script src>` в шаблоне
**Почему плохо:** дублируются ресурсы, нарушается порядок подключения и конфликтует оптимизация ядра.
**Как надо:** подключать CSS и JS через `Asset::getInstance()->addCss()` и `Asset::getInstance()->addJs()`.

### ❌ Отдельный вызов ShowCSS() в шаблоне
**Почему плохо:** `ShowHead()` уже вызывает `ShowCSS()`, поэтому повторный вызов дублирует вывод и может нарушить порядок стилей.
**Как надо:** выводить только `ShowHead()`; `SetAdditionalCSS()` продолжает работать и передает файл в `addCss()`, но в новом коде вызывайте `Asset::getInstance()->addCss()` напрямую.

### ❌ Ожидание, что CSS изменится при включенной оптимизации
**Почему плохо:** браузер может получать объединенный файл из `/bitrix/cache/css/`, а не исходный CSS, поэтому изменения не видны.
**Как надо:** временно отключить объединение CSS, очистить кеш Bitrix Framework и кеш браузера, проверить исходный файл, затем включить оптимизацию обратно.

### ❌ Правка style.css не того шаблона компонента
**Почему плохо:** стиль не применится, если компонент подключен с другим шаблоном, а правила лежат в `.default`.
**Как надо:** проверить второй параметр `IncludeComponent()` и менять `style.css` именно этого шаблона.

## Исключения и legacy

- `SetAdditionalCSS()` — старый способ: он передает файл в `addCss()`, но в новом коде вызывают `Asset::getInstance()->addCss()` напрямую.

## Чек-лист

- [ ] CSS и JS подключены через `Asset`, а не тегами `<link>` и `<script src>`?
- [ ] Файлы выводятся через `$APPLICATION->ShowHead()` в `header.php`?
- [ ] Инициализация скрипта из `<head>` обернута в `DOMContentLoaded`?
- [ ] Отдельный вызов `ShowCSS()` в шаблоне отсутствует?
- [ ] При невидимых изменениях CSS отключено объединение и очищен кеш?

## Связанные разделы

- @docs/cms-basics/styles/css-placement.md — где хранить CSS.
- @docs/cms-basics/styles/site-template-styles.md — файлы стилей шаблона сайта.
- @docs/cms-basics/styles/component-and-extension.md — стили компонентов и расширений.
- @docs/cms-basics/site-templates/template-conventions.md — общие соглашения по шаблонам и ресурсам.
