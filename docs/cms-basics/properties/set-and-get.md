---
title: "Установка и чтение свойств страницы и раздела"
description: "Методы SetPageProperty, SetDirProperty, GetPageProperty, GetDirProperty и GetProperty, ограничения формы редактирования и файл .section.php."
ai_summary: "Свойства страницы задают SetPageProperty(), раздела — через .section.php или временно методом SetDirProperty(). Читают их GetPageProperty(), GetDirProperty() и GetProperty(); последний сначала смотрит страницу, затем раздел. Чтобы форма «Заголовок и свойства страницы» видела значения, вызовы размещают в первом PHP-блоке строковыми литералами."
tags: [bitrix, properties, setpageproperty, setdirproperty, getproperty]
---

# Установка и чтение свойств страницы и раздела

## Описание

Свойство текущей страницы задают методом `SetPageProperty(property_id, property_value, Options)`:

- `property_id` — код свойства;
- `property_value` — значение;
- `Options` — массив дополнительных настроек, необязательный параметр.

Чтобы форма *Заголовок и свойства страницы* могла прочитать и изменить свойства, разместите вызовы в первом PHP-блоке файла страницы, запишите каждый вызов на одной строке и передайте код и значение строковыми литералами — без переменных, конкатенации и третьего аргумента.

Свойства раздела сохраняют в файле `.section.php` папки: массив `$arDirProperties` задает свойства, переменная `$sSectionName` — название раздела для навигационной цепочки. Метод `SetDirProperty(property_id, property_value, path)` меняет значение только в памяти на время текущего запроса и не записывает данные в файл.

## Границы

- Покрывает: `SetPageProperty()`, `SetDirProperty()`, `GetPageProperty()`, `GetDirProperty()`, `GetProperty()`, файл `.section.php` с `$arDirProperties` и `$sSectionName`.
- Не покрывает: вывод значений и приоритет, назначение свойств и типы.
- Смежное — `@docs/cms-basics/properties/overview.md`, `@docs/cms-basics/properties/output-and-priority.md`.

## Как выбрать

- Значение должно редактироваться в форме — строковые литералы в первом PHP-блоке.
- Значение вычисляется динамически — задавать в коде компонента и не рассчитывать на форму.
- Нужно значение с учетом наследования раздела — `GetProperty()`.

## Пример

```php
<?php
require($_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php');

$APPLICATION->SetPageProperty('keywords', 'Ключевые слова');
$APPLICATION->SetPageProperty('description', 'SEO описание');
$APPLICATION->SetPageProperty('title', 'Заголовок окна браузера');
?>
```

Файл `/products/.section.php`:

```php
<?php
$sSectionName = 'Продукция';
$arDirProperties = [
    'description' => 'SEO описание для всего раздела',
    'keywords' => 'Ключевые слова для всего раздела',
    'title' => 'Заголовок окна браузера для всего раздела',
];
?>
```

Чтение: `GetPageProperty(property_id, default_value)` возвращает свойство страницы, `GetDirProperty(property_id, path, default_value)` — свойство раздела, `GetProperty(property_id, default_value)` сначала проверяет страницу, затем раздел с учетом наследования.

```php
<?php
$keywords = $APPLICATION->GetProperty('keywords');
$description = $APPLICATION->GetProperty('description', 'Значение по умолчанию');
$title = $APPLICATION->GetProperty('title');
?>
```

## Антипаттерны

### ❌ Динамические значения в SetPageProperty() в первом PHP-блоке
**Почему плохо:** форма редактирования не извлекает значения из переменных, конкатенации и третьего аргумента, поэтому свойства не видны в интерфейсе и теряются при сохранении страницы.
**Как надо:** для значений, которые должны редактироваться, использовать строковые литералы; динамические свойства задавать в коде компонента и управлять ими только в коде.

### ❌ Ожидание, что SetDirProperty() сохранит значение
**Почему плохо:** метод меняет свойство только в памяти на время запроса. Следующий запрос вернет значение из `.section.php` или унаследованное.
**Как надо:** постоянные значения записывать в `.section.php` или через интерфейс свойств папки.

### ❌ SetDirProperty() для другого раздела без пути при чтении
**Почему плохо:** `GetDirProperty()` без пути читает текущий раздел, поэтому установка значения для `/products/` не изменит описание страницы из другого раздела.
**Как надо:** передавать один и тот же путь и в `SetDirProperty()`, и в `GetDirProperty()`.

## Чек-лист

- [ ] Вызовы `SetPageProperty()` стоят в первом PHP-блоке и записаны одной строкой?
- [ ] Код и значение переданы строковыми литералами без переменных и конкатенации?
- [ ] Для постоянного значения раздела используется `.section.php`, а не `SetDirProperty()`?
- [ ] Один и тот же путь передан в `SetDirProperty()` и `GetDirProperty()`?
- [ ] Для чтения с учетом наследования используется `GetProperty()`?

## Связанные разделы

- @docs/cms-basics/properties/overview.md — назначение свойств и типы.
- @docs/cms-basics/properties/output-and-priority.md — вывод и приоритет значений.
- @docs/cms-basics/breadcrumbs/overview-and-sources.md — переменная $sSectionName.
