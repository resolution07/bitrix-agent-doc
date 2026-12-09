---
title: "Пассивный шаблон страницы"
description: "Как создать пассивный шаблон страницы с готовым контентом, подключить его через .content.php и добавить языковые файлы для названий шаблонов."
ai_summary: "Пассивный шаблон — PHP-файл с заготовленным содержимым новой страницы. Его создают копированием standard.php или с нуля, а в .content.php добавляют строку с именем файла, названием и сортировкой. Многоязычные названия задают через Loc::loadMessages и файлы lang/ru/page_templates/.content.php."
tags: [bitrix, page-templates, passive-template, content-php, localization]
---

# Пассивный шаблон страницы

## Описание

Пассивный шаблон — это PHP-файл с готовым содержимым новой страницы. Он может содержать HTML-разметку, PHP-код и вызовы компонентов. При создании страницы контент-менеджер редактирует заготовленное содержимое в визуальном редакторе.

Создать пассивный шаблон можно двумя способами:

- скопировать штатный `/bitrix/templates/.default/page_templates/standard.php` в `/local/templates/.default/page_templates/` и отредактировать копию;
- создать файл с нуля в папке `/local/templates/[идентификатор_шаблона]/page_templates`, например `new.php`, и убедиться, что в начале и конце есть вызовы `header.php` и `footer.php`.

Чтобы шаблон появился в меню создания страницы, в файл `.content.php` этой папки добавляют строку:

```php
$TEMPLATE['new.php'] = ['name' => 'Новый шаблон', 'sort' => 4];
```

Здесь `'new.php'` — имя файла шаблона, `'Новый шаблон'` — название для контент-менеджера, `'sort' => 4` — порядок отображения.

## Границы

- Покрывает: пассивный шаблон с готовым содержимым, копирование `standard.php`, запись в `.content.php`, языковые файлы `lang/ru/page_templates/.content.php`.
- Не покрывает: активные шаблоны с мастером создания, общее размещение шаблонов страниц.
- Смежное — `@docs/cms-basics/page-templates/overview.md`, `@docs/cms-basics/page-templates/active-template.md`.

## Как выбрать

- Нужен шаблон на основе штатного — скопировать `standard.php` в `/local/templates/.default/page_templates/`.
- Нужен свой набор блоков — создать файл с нуля и указать его в `.content.php`.

## Пример

Файл `.content.php` с двумя шаблонами и языковыми сообщениями:

```php
<?php
use Bitrix\Main\Localization\Loc;

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

Loc::loadMessages(__FILE__);

$TEMPLATE['standard.php'] = ['name' => Loc::getMessage('standard'), 'sort' => 1];
$TEMPLATE['new.php'] = ['name' => Loc::getMessage('new'), 'sort' => 4];
```

Языковые файлы хранят в папке `lang` того шаблона сайта, где расположен файл страницы: для общего шаблона — `/local/templates/.default/lang/`, для конкретного — `/local/templates/[идентификатор_шаблона]/lang/`. Например, `/local/templates/[идентификатор_шаблона]/lang/ru/page_templates/.content.php`:

```php
<?php
$MESS['standard'] = 'Стандартная страница';
$MESS['new'] = 'Новый шаблон';
```

## Антипаттерны

### ❌ Названия шаблонов прямо в .content.php без языковых файлов
**Почему плохо:** при многоязычном сайте название шаблона остается на одном языке, и редактор другого языка видит непереведенную строку.
**Как надо:** вызывать `Loc::loadMessages(__FILE__)` и задавать названия через `Loc::getMessage()`, а переводы хранить в `lang/<язык>/page_templates/.content.php`.

### ❌ Забыть добавить запись в .content.php
**Почему плохо:** файл шаблона существует, но в меню создания страницы не появляется — система берет список шаблонов только из служебного файла.
**Как надо:** добавлять строку `$TEMPLATE['имя_файла.php'] = ['name' => ..., 'sort' => ...];` в `.content.php` нужной папки.

## Чек-лист

- [ ] Для шаблона добавлена строка в `.content.php` с именем файла, названием и `sort`?
- [ ] Названия заданы через `Loc::getMessage()` и языковые файлы?
- [ ] В начале и конце файла шаблона есть `header.php` и `footer.php`?
- [ ] Файл шаблона лежит в `/local/templates/`, а не в `/bitrix/templates/`?
- [ ] Переводы лежат в `lang/<язык>/page_templates/.content.php`?

## Связанные разделы

- @docs/cms-basics/page-templates/overview.md — назначение и размещение шаблонов страниц.
- @docs/cms-basics/page-templates/active-template.md — активный шаблон с мастером.
- @docs/advanced/localization/language-files.md — языковые файлы.
