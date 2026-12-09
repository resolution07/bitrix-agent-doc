---
title: "Структура и размещение компонентов Bitrix"
description: "Состав папки компонента (lang, templates, .description.php, .parameters.php, class.php, component.php), размещение системных и пользовательских компонентов, защита файлов и правила именования."
ai_summary: "Компонент хранит все файлы в одной папке: /lang/, /templates/, .description.php, .parameters.php, class.php или component.php. Системные компоненты лежат в /bitrix/components/bitrix/ (изменять нельзя), пользовательские — в /local/components/. Подпапка задает пространство имен, полное имя компонента: пространство_имен:имя_компонента. Каждый исполняемый PHP-файл начинают с B_PROLOG_INCLUDED; языковые файлы lang/**/*.php — исключение."
tags: [bitrix, components, structure, namespace, local, b-prolog-included]
---

# Структура и размещение компонентов Bitrix

## Описание

Компонент в Bitrix Framework хранит все необходимые файлы в одной папке. Эти файлы не могут использоваться отдельно.

Папка компонента может содержать:

- `/lang/` — языковые файлы для переводов.
- `/templates/` — шаблоны отображения компонента. Может отсутствовать, если шаблонов нет.
- `.description.php` — название, описание и положение компонента в дереве визуального редактора. Обязателен для использования в редакторе.
- `.parameters.php` — входные параметры компонента для редактора. Обязателен для использования в редакторе. Параметры в логике будут работать и без файла, но тогда компонент нельзя полноценно настроить.
- `class.php` — логика работы компонента.
- `component.php` — логика работы компонента без класса. Такой вариант встречается в системных компонентах, например `bitrix:news.list` и `bitrix:news.detail`. Система подключает `component.php`, если в папке компонента нет класса из `class.php`.

В Bitrix Framework компоненты размещаются в определенных папках:

- Системные компоненты находятся в `/bitrix/components/bitrix/`. Эта папка обновляется системой, изменять ее нельзя.
- Пользовательские компоненты следует хранить в `/local/components/`.

## Границы

- Покрывает: состав папки компонента (`lang/`, `templates/`, `.description.php`, `.parameters.php`, `class.php`, `component.php`), размещение в `/local/components/` и именование.
- Не покрывает: правила проектирования и наполнение `class.php`.
- Смежное — `@docs/framework/components/component-conventions.md` — правила; `@docs/framework/components/class-php.md` — `class.php`.

## Как выбрать

- Если компонент свой — размещать в `/local/components/<namespace>/<name>/`.
- Если компонент системный — не изменять, а копировать в `/local/components/`.
- Если компонент с классом — `class.php`, без класса — `component.php`.

## Защита файлов

В начале каждого исполняемого PHP-файла компонента ставят проверку:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

Проверка обязательна в `class.php`, `component.php`, `.parameters.php`, `.description.php`, `template.php`, `result_modifier.php`, `component_epilog.php`, `section.php` и вспомогательных исполняемых файлах.

В `lang/**/*.php` проверку не ставят: это массивы `$MESS`, которые подключает только ядро.

## Языковые файлы и наследование

- `Loc::loadMessages(__FILE__)` вызывают только в `class.php`.
- `.description.php`, `.parameters.php` и `template.php` получают языковые файлы от ядра автоматически.
- Родительский компонент подключают только в `class.php` через `CBitrixComponent::includeComponentClass()`.
- Каждый `.parameters.php` содержит полный список параметров и не подключает общий `parameters_helper.php`.

Подробнее — в статьях `@docs/framework/components/component-language-files.md` и `@docs/framework/components/component-inheritance.md`.

## Параметры

**Именование.** Название подпапки в `/local/components/` образует пространство имен (namespace) компонентов. Например, системные компоненты находятся в пространстве имен `bitrix`. Для пользовательских компонентов необходимо создать свое пространство имен.

Имена компонентов имеют вид `идентификатор1.идентификатор2...`. Например, `catalog`, `catalog.list`, `catalog.section.element`. Рекомендуется строить имена иерархически, начиная с общего понятия и заканчивая конкретным назначением компонента. Полное имя компонента включает пространство имен: `пространство_имен:имя_компонента`. Например, `bitrix:catalog.list`.

## Антипаттерны

### ❌ Изменение системных компонентов в /bitrix/components/bitrix/

**Почему плохо:** эта папка обновляется системой — правки будут потеряны при обновлении ядра.

**Как надо:** скопируйте компонент в `/local/components/` под своим пространством имен и изменяйте копию.

### ❌ Файл компонента без `B_PROLOG_INCLUDED`

**Почему плохо:** файл можно открыть напрямую по URL, и он выполнится вне ядра.

**Как надо:** добавлять проверку в начало каждого исполняемого PHP-файла компонента.

### ❌ Родительский класс подключают через `require_once`

**Почему плохо:** ручной путь обходит карту классов компонентов и может привести к повторному объявлению класса.

**Как надо:** `CBitrixComponent::includeComponentClass('vendor:main.list')` в `class.php`.

## Чек-лист

- [ ] Компонент лежит в `/local/components/` под своим пространством имен?
- [ ] Полное имя компонента имеет вид `пространство_имен:имя_компонента`?
- [ ] Все исполняемые PHP-файлы начинаются с проверки `B_PROLOG_INCLUDED`?
- [ ] В `lang/**/*.php` нет проверки `B_PROLOG_INCLUDED`?
- [ ] Системные компоненты в `/bitrix/components/bitrix/` не изменены?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила проектирования компонента.
- @docs/framework/components/component-basics.md — что такое компонент и когда его использовать.
- @docs/framework/components/include-component.md — подключение компонента.
- @docs/framework/components/class-php.md — логика компонента в `class.php`.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
