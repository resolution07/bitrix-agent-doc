---
title: "Серверная сборка метки: класс Label"
description: "PHP-класс Bitrix\\UI\\Public\\System\\Label\\Label: create и конструктор, перечисления Style, Size, Icon, сеттеры и цепочка вызовов при выводе метки в шаблоне."
ai_summary: "PHP-класс Label собирает разметку метки строкой и сам загружает расширение ui.system.label. create() и конструктор принимают один массив: value, style, size, icon, bordered, title, className, dataset, attributes. Сеттеры возвращают объект и объединяются в цепочку."
tags: [bitrix, ui, label, php, template]
---

# Серверная сборка метки: класс Label

## Описание

Класс `\Bitrix\UI\Public\System\Label\Label` собирает разметку метки на сервере и возвращает ее строкой. Способ подходит для шаблонов компонентов и страниц, где метку выводят вместе с остальным HTML, а не создают из JavaScript.

Метод `render()` сам загружает расширение `ui.system.label`, поэтому отдельный вызов `Extension::load()` не нужен. Метку класс выводит тегом `div`.

Фильтры принимают только значения перечислений. Строку в массиве параметров класс молча пропустит и оставит значение по умолчанию, а строка в сеттере `setStyle()`, `setSize()` или `setIcon()` вызовет `TypeError`.

Перечисления `Size` и `Icon` повторяют объекты `LabelSize` и `LabelIcon` из JavaScript. Перечисление `Style` короче: значений `TINTED_ALERT`, `TINTED_VIOLET`, `FILLED_BITRIX_GPT`, `TINTED_BITRIX_GPT` и `OUTLINE_BITRIX_GPT` в нем нет.

## Границы

- Покрывает: `Bitrix\UI\Public\System\Label\Label` — `create()`, конструктор, перечисления `Style`, `Size`, `Icon`, сеттеры и `render()`.
- Не покрывает: JS-класс `Label`, Vue-компонент, стили системной метки.
- Смежное — `@docs/ui/system/label.md`; вывод в шаблоне — `@docs/framework/components/include-component.md`.

## Как выбрать

- Если метка выводится в готовом HTML шаблона — PHP-класс `Label`.
- Если метка создается в браузере — JS-класс `Label` или Vue-компонент.
- Если нужна цепочка вызовов — `new Label()` и сеттеры до `render()`.

## Параметры

Массив параметров конструктора и `create()`:

- `value` — текст метки; класс экранирует значение, HTML-теги не обрабатываются.
- `style` — стиль из перечисления `Style`, по умолчанию `Style::FILLED`.
- `size` — размер из `Size`, по умолчанию `Size::MD`.
- `icon` — иконка из `Icon`; `Icon::NONE` оставляет метку текстовой.
- `bordered` — внутренняя рамка.
- `title` — атрибут `title` для подсказки браузера.
- `className` — CSS-классы через пробел.
- `classList` — массив CSS-классов.
- `dataset` — массив data-атрибутов.
- `attributes` — массив произвольных атрибутов тега.

Сеттеры: `setValue()`, `setStyle()`, `setSize()`, `setIcon()`, `setBordered()`, `setTitle()`, `addClass()`, `addClasses()`, `addDataAttribute()`, `setAttribute()`. Метод `setAttribute('class', ...)` не перезаписывает атрибут, а добавляет классы к собранному списку.

## Пример

```php
use Bitrix\UI\Public\System\Label\Label;
use Bitrix\UI\Public\System\Label\Size;
use Bitrix\UI\Public\System\Label\Style;

echo Label::create([
    'value' => 'Проведен',
    'style' => Style::TINTED_SUCCESS,
    'size' => Size::SM,
])->render();
```

```php
use Bitrix\UI\Public\System\Label\Icon;
use Bitrix\UI\Public\System\Label\Label;
use Bitrix\UI\Public\System\Label\Style;

$label = new Label();

echo $label
    ->setValue('Проверяется')
    ->setStyle(Style::TINTED_WARNING)
    ->setIcon(Icon::PROCESS_STROKE)
    ->setBordered()
    ->addClass('document-status')
    ->addDataAttribute('document-id', 12)
    ->render()
;
```

## Антипаттерны

### ❌ Строка вместо значения перечисления
```php
// ПЛОХО
echo Label::create(['value' => 'Готово', 'style' => 'tinted-success'])->render();
```
**Почему плохо:** строка в массиве параметров молча игнорируется, и метка выводится со стилем по умолчанию — ошибку легко не заметить.
**Как надо:** передавать `Style::TINTED_SUCCESS`.

### ❌ Вывод пользовательского текста с HTML
```php
// ПЛОХО
echo Label::create(['value' => '<b>' . $name . '</b>'])->render();
```
**Почему плохо:** класс экранирует значение, поэтому теги попадут в текст метки как символы.
**Как надо:** передавать чистый текст и оформлять его стилями метки.

### ❌ `Extension::load()` вместе с `render()`
```php
// ПЛОХО
\Bitrix\Main\UI\Extension::load('ui.system.label');
echo Label::create(['value' => 'Новый'])->render();
```
**Почему плохо:** метод `render()` загружает расширение сам, повторный вызов создает лишнюю работу.
**Как надо:** вызывать только `render()`.

## Чек-лист

- [ ] Передаются ли в параметрах значения перечислений `Style`, `Size`, `Icon`?
- [ ] Не вызывается ли `Extension::load('ui.system.label')` вместе с `render()`?
- [ ] Передается ли в `value` чистый текст без HTML?
- [ ] Учтено ли, что `setAttribute('class', ...)` добавляет классы, а не перезаписывает?
- [ ] Вызывается ли `render()` один раз в конце цепочки?

## Связанные разделы

- @docs/ui/system/label.md — параметры и стили метки.
- @docs/ui/system/label-vue.md — Vue-компонент метки.
- @docs/framework/components/include-component.md — вывод в шаблоне компонента.
