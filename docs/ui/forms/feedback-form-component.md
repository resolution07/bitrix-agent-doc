---
title: "Компонент формы обратной связи"
description: "Компонент bitrix:ui.feedback.form: параметры ID, FORMS, PORTAL_URI, TITLE, PRESETS, VIEW_TARGET, air, USE_UI_TOOLBAR, INLINE и открытие через Form.getById."
ai_summary: "Компонент bitrix:ui.feedback.form выбирает форму при выводе страницы и рисует кнопку, поэтому работает для гостей. Параметры: ID, FORMS, PORTAL_URI, TITLE, PRESETS, VIEW_TARGET, air, USE_UI_TOOLBAR, INLINE, SHOW_TITLE. VIEW_TARGET=false выводит кнопку на месте вызова, INLINE=true встраивает форму."
tags: [bitrix, ui, feedback-form, component, php, sidepanel]
---

# Компонент формы обратной связи

## Описание

Компонент `bitrix:ui.feedback.form` выбирает форму при выводе страницы и рисует кнопку. Нажатие на кнопку открывает форму в боковой панели. Запроса к серверу при этом нет, поэтому кнопка работает и для неавторизованного пользователя.

Подключают компонент методом `$APPLICATION->IncludeComponent()`. Компоненту отдельная загрузка расширений не нужна: его шаблон подключает `ui.feedback.form`, а для кнопки — еще боковую панель и `ui.buttons`.

## Границы

- Покрывает: компонент `bitrix:ui.feedback.form`, его параметры `ID`, `FORMS`, `PORTAL_URI`, `TITLE`, `PRESETS`, `VIEW_TARGET`, `air`, `USE_UI_TOOLBAR`, `INLINE`, `SHOW_TITLE`.
- Не покрывает: открытие формы методом `Form.open()`, набор форм и правила выбора по региону.
- Смежное — `@docs/ui/forms/feedback-form.md`, `@docs/ui/forms/feedback-form-forms.md`.

## Как выбрать

- Если нужна кнопка в области `pagetitle` — оставьте `VIEW_TARGET` по умолчанию; если на месте вызова — `VIEW_TARGET => false`.
- Если нужна форма вместо кнопки — передайте `INLINE => true`; если нужна кнопка — не задавайте `INLINE`.
- Если кнопка нужна в панели инструментов — задайте `air => true` вместе с `USE_UI_TOOLBAR => 'Y'`.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `ID` | `string` | Обязательный. Идентификатор формы на странице. Из него компонент собирает `id` кнопки: `<ID>-button` |
| `FORMS` | `array` | Обязательный. Набор форм с ключами `id`, `sec`, `lang`, `zones` |
| `PORTAL_URI` | `string` | Адрес Битрикс24, где созданы формы |
| `TITLE` | `string` | Текст кнопки и заголовок над формой. По умолчанию «Обратная связь» на языке страницы |
| `PRESETS` | `array` | Значения, которые уходят вместе с заполненной формой |
| `VIEW_TARGET` | `string` или `false` | Область отложенного вывода для кнопки. По умолчанию `pagetitle`; `false` выводит кнопку на месте вызова |
| `air` | `bool` | Со значением `true` рисует кнопку в air-оформлении |
| `USE_UI_TOOLBAR` | `string` | Со значением `Y` добавляет кнопку в панель инструментов `ui.toolbar`. Работает только с `air` = `true` |
| `INLINE` | `bool` | Со значением `true` встраивает форму в страницу вместо кнопки |
| `SHOW_TITLE` | `string` | Со значением `N` скрывает заголовок над встроенной формой. Работает только с `INLINE` = `true` |

Компонент ничего не выводит, если `ID` пустой, `FORMS` пустой или не массив, или ни одна форма не подошла по региону. Параметра для запасной формы, как `defaultForm` у `Form.open()`, у компонента нет.

По умолчанию шаблон выводит кнопку в область `pagetitle`: кнопка появится там, где шаблон сайта вызывает `$APPLICATION->ShowViewContent('pagetitle')`. Если шаблон сайта эту область не выводит, кнопки не будет.

## Пример

```php
<?php

global $APPLICATION;

$APPLICATION->IncludeComponent(
    'bitrix:ui.feedback.form',
    '',
    [
        'ID' => 'documents-feedback',
        'PORTAL_URI' => 'https://example.bitrix24.com',
        'TITLE' => 'Отзыв о списке документов',
        'FORMS' => [
            ['id' => 12, 'sec' => 'a1b2c3', 'lang' => 'ru', 'zones' => ['ru', 'by', 'kz']],
            ['id' => 14, 'sec' => 'd4e5f6', 'lang' => 'en', 'zones' => ['en']],
        ],
        'PRESETS' => [
            'source' => 'documents-list',
        ],
        'VIEW_TARGET' => false,
    ]
);
```

Открыть форму компонента из своего кода:

```js
import { Form } from 'ui.feedback.form';

const form = Form.getById('documents-feedback');

if (form)
{
    form.openPanel();
}
```

`Form.getById()` сравнивает идентификатор строго, вместе с типом; компонент приводит `ID` к строке, поэтому и в метод передавайте строку.

Встроенная форма: `'INLINE' => true` выводит пустой блок с `id` вида `<ID>-node` и сразу загружает в него CRM-форму. Боковая панель в этом режиме не нужна, `VIEW_TARGET` не действует.

## Антипаттерны

### ❌ Строка 'Y' вместо true для INLINE
```php
// ПЛОХО: появится кнопка, а не встроенная форма
'INLINE' => 'Y',
```
**Почему плохо:** компонент сравнивает значение строго; строка `'Y'` встроенную форму не включает.
**Как надо:** передавать булево `'INLINE' => true`.

### ❌ USE_UI_TOOLBAR без air
```php
// ПЛОХО: кнопка не попадет в панель
'USE_UI_TOOLBAR' => 'Y',
```
**Почему плохо:** параметр действует только вместе с `air` = `true`; без него компонент выводит обычную кнопку в разметку.
**Как надо:** передавать `'air' => true` и `'USE_UI_TOOLBAR' => 'Y'` вместе.

### ❌ getById() с числом
```js
// ПЛОХО: вернется null
const form = Form.getById(42);
```
**Почему плохо:** метод сравнивает идентификатор строго вместе с типом, а компонент приводит `ID` к строке.
**Как надо:** передавать строку: `Form.getById('42')`.

## Чек-лист

- [ ] `ID` и `FORMS` заполнены, а `FORMS` — непустой массив?
- [ ] Для `INLINE` передано булево `true`, а не строка `'Y'`?
- [ ] `USE_UI_TOOLBAR` используется только вместе с `air => true`?
- [ ] `PORTAL_URI` указывает на ваш Битрикс24, со схемой `https://` и без косой черты в конце?
- [ ] Идентификатор в `Form.getById()` передан строкой?
- [ ] Шаблон сайта выводит область `pagetitle`, если `VIEW_TARGET` не отключен?

## Связанные разделы

- @docs/ui/forms/feedback-form.md — открытие формы из JavaScript.
- @docs/ui/forms/feedback-form-forms.md — набор форм и выбор по региону.
- @docs/ui/forms/feedback-form-presets.md — данные вместе с формой.
