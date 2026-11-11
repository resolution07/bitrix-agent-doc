---
title: "Фильтр, HTML и стандартные элементы панели"
description: "ui.toolbar: addFilter и setFilter, свой HTML вокруг заголовка, звезда избранного, копирование ссылки, кнопка фокус-режима и отключение панели."
ai_summary: "addFilter() подключает bitrix:main.ui.filter,setFilter() принимает готовый HTML, панель выводит только один фильтр. Свой HTML размещают методами addBeforeTitleBoxHtml, addBeforeTitleHtml, addAfterTitleHtml, addUnderTitleHtml и addRightCustomHtml. Звезда, копирование ссылки и фокус-режим управляются отдельными методами; disable() выключает панель."
tags: [bitrix, ui, toolbar, php, filter, html]
---

# Фильтр, HTML и стандартные элементы панели

## Описание

Кроме заголовка и кнопок панель выводит фильтр, готовую разметку в пяти местах и три стандартных элемента: звезду избранного, кнопку копирования ссылки и кнопку фокус-режима. Все три элемента находятся в блоке заголовка, и `hideTitle()` скрывает их вместе с заголовком.

## Параметры

Фильтр: `addFilter()` подключает компонент `bitrix:main.ui.filter` с переданными параметрами и сохраняет его HTML в панели. Панель выводит только один фильтр: повторный вызов заменяет предыдущую разметку. `setFilter()` принимает готовый HTML, если фильтр уже отрисовал другой код; `getFilter()` возвращает разметку или `null`. В air-дизайне панель подключает фильтр с темой `Theme::AIR` и отключает автофокус.

Свой HTML:

| Метод | Куда попадает разметка |
| --- | --- |
| `addBeforeTitleBoxHtml(string $html)` | В начале блока заголовка, перед всей строкой заголовка |
| `addBeforeTitleHtml(string $html)` | В строке заголовка, перед его текстом |
| `addAfterTitleHtml(string $html)` | Внутри блока заголовка, после текста и кнопок |
| `addUnderTitleHtml(string $html)` | Под заголовком как подзаголовок |
| `addRightCustomHtml(string $html, array $options = [])` | В правой части панели, после правых кнопок; опция `align => 'right'` прижимает блок к краю |

Каждый метод хранит одно значение: повторный вызов заменяет предыдущую разметку. Если в одном месте нужно несколько элементов, соберите их в одну строку. Парные методы чтения возвращают `null`, если разметка не задана.

Звезда: `addFavoriteStar()`, `deleteFavoriteStar()`, `hasFavoriteStar()`. Панель показывает звезду по умолчанию, но только когда заголовок не пустой. Адрес и название пункта задают параметры компонента или свойства страницы `FavoriteUrl` и `FavoriteTitleTemplate`.

Копирование ссылки: `setCopyLinkButton()` добавляет кнопку, которая копирует ссылку в буфер и показывает подтверждение. Ключи массива: `link` (без него копируется адрес страницы без параметров слайдера), `title`, `successfulCopyMessage`. Без аргументов используются тексты по умолчанию, `null` убирает кнопку.

Фокус-режим: `addFullscreenButton()`, `removeFullscreenButton()`, `hasFullscreenButton()`. По умолчанию кнопки нет — она зависит от опции `toolbar_fullscreen_button` модуля `ui`.

Отключение: `disable()` выключает панель, `enable()` включает, `isEnabled()` возвращает состояние.

## Пример

```php
use Bitrix\UI\Toolbar\Facade\Toolbar;

Toolbar::addFilter([
    'FILTER_ID' => 'orders_filter',
    'GRID_ID' => 'orders_grid',
    'FILTER' => [
        ['id' => 'FIND', 'name' => 'Поиск'],
        ['id' => 'STATUS', 'name' => 'Статус', 'type' => 'list'],
    ],
    'ENABLE_LABEL' => true,
]);
```

```php
Toolbar::addUnderTitleHtml('<span class="orders-subtitle">Обновлено ' . htmlspecialcharsbx($updateTime) . '</span>');
Toolbar::addRightCustomHtml($counterHtml, ['align' => 'right']);
```

```php
Toolbar::setCopyLinkButton([
    'link' => 'https://portal.example.com/orders/detail/42/',
    'title' => 'Скопировать ссылку на заказ',
    'successfulCopyMessage' => 'Ссылка скопирована',
]);
```

## Антипаттерны

### ❌ Пользовательские данные в HTML без экранирования
```php
// ПЛОХО: XSS
Toolbar::addUnderTitleHtml('<span>' . $userName . '</span>');
```
**Почему плохо:** панель выводит переданную строку как есть, поэтому неэкранированные данные дают XSS-уязвимость.
**Как надо:** экранировать значения: `htmlspecialcharsbx($userName)`.

### ❌ Два вызова addUnderTitleHtml для двух элементов
```php
// ПЛОХО: первый подзаголовок пропадет
Toolbar::addUnderTitleHtml('<span>Обновлено сейчас</span>');
Toolbar::addUnderTitleHtml('<span>Всего 12</span>');
```
**Почему плохо:** каждый метод хранит одно значение, повторный вызов заменяет предыдущую разметку.
**Как надо:** собирать несколько элементов в одну строку и передавать одним вызовом.

### ❌ Кнопка фокус-режима вне шаблона Битрикс24
```php
// ПЛОХО: клик ничего не изменит
Toolbar::addFullscreenButton();
```
**Почему плохо:** переключение режима работает в шаблоне Битрикс24: кнопка вызывает метод этого шаблона; в других шаблонах клик ничего не изменит.
**Как надо:** включать кнопку только там, где шаблон поддерживает полноэкранный режим.

## Связанные разделы

- @docs/ui/controls/toolbar.md — заголовок и устройство панели.
- @docs/ui/controls/toolbar-buttons.md — кнопки панели.
- @docs/ui/controls/toolbar-js.md — компонент и JavaScript API.
