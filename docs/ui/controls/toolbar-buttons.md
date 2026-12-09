---
title: "Кнопки панели инструментов"
description: "addButton в ui.toolbar: места ButtonLocation, иконка свернутой кнопки, deleteButtons, shuffleButtons и оформление кнопок в air-дизайне."
ai_summary: "addButton() принимает объект Button или массив параметров и место из ButtonLocation: RIGHT (по умолчанию), AFTER_TITLE, AFTER_FILTER, AFTER_NAVIGATION. Для свертывания кнопке нужна иконка или dataset toolbar-collapsed-icon. deleteButtons() удаляет по фильтру, shuffleButtons() меняет порядок для RIGHT и AFTER_FILTER."
tags: [bitrix, ui, toolbar, buttons, php, air-design]
---

# Кнопки панели инструментов

## Описание

Метод `addButton()` принимает объект `Bitrix\UI\Buttons\Button` или массив его параметров. Вторым аргументом метод принимает место в панели. Панель размещает элементы в фиксированном порядке слева направо: блок заголовка, кнопки после заголовка, фильтр вместе со своими кнопками, правые кнопки, произвольный HTML справа.

## Границы

- Покрывает: `addButton()`, места `ButtonLocation`, сворачивание кнопок, `deleteButtons()`, `shuffleButtons()`, `getButtons()` и air-оформление панели.
- Не покрывает: заголовок панели, фильтр и стандартные элементы, компонент и JavaScript API.
- Смежное — `@docs/ui/controls/toolbar.md`, `@docs/ui/controls/toolbar-elements.md`.

## Как выбрать

- Главное действие страницы — `AFTER_TITLE`; вторичные — `RIGHT`; кнопки фильтра — `AFTER_FILTER`.
- Нужно поменять порядок — `shuffleButtons()` только для `RIGHT` и `AFTER_FILTER`.

## Параметры

| Константа `ButtonLocation` | Куда попадает кнопка |
| --- | --- |
| `RIGHT` | В правую группу кнопок. Используется, если второй аргумент не передан |
| `AFTER_TITLE` | Сразу после заголовка, перед фильтром. Место для главного действия страницы |
| `AFTER_FILTER` | В блок фильтра, справа от него. Кнопки видны, только когда панель выводит фильтр |
| `AFTER_NAVIGATION` | В область собственной навигации панели; `bitrix:ui.toolbar` такую область не выводит и показывает кнопку в правой группе |

```php
use Bitrix\UI\Buttons\Button;
use Bitrix\UI\Buttons\Color;
use Bitrix\UI\Buttons\JsCode;
use Bitrix\UI\Toolbar\ButtonLocation;
use Bitrix\UI\Toolbar\Facade\Toolbar;

// объект кнопки
Toolbar::addButton(
    new Button([
        'text' => 'Создать',
        'color' => Color::PRIMARY,
        'onclick' => new JsCode('openCreateSlider();'),
    ]),
    ButtonLocation::AFTER_TITLE
);

// массив параметров, панель сама создаст объект Button
Toolbar::addButton([
    'text' => 'Настройки',
    'color' => Color::LIGHT_BORDER,
    'link' => '/orders/settings/',
]);
```

Панель сравнивает свою ширину с шириной содержимого. Если кнопки не помещаются, она сворачивает их до иконок, начиная с самой правой. Свернуть можно только кнопку с иконкой: для кнопки без иконки задайте ключ `toolbar-collapsed-icon` в `dataset`.

`deleteButtons()` принимает функцию-фильтр: панель вызывает ее для каждой кнопки с самой кнопкой и местом и удаляет кнопку, если функция вернула `true`. `shuffleButtons()` принимает функцию и место: функция получает массив кнопок и должна вернуть новый массив, иначе метод выбросит `ArgumentTypeException`; работает только для `RIGHT` и `AFTER_FILTER`. `getButtons()` возвращает все кнопки панели одним массивом.

Если в шаблоне сайта определена константа `AIR_SITE_TEMPLATE`, панель сама переводит добавленные кнопки в air-оформление. Правым кнопкам без явного размера ставится `Size::SMALL`. `hasAirDesign()` сообщает, включен ли режим.

## Пример

```php
use Bitrix\UI\Buttons\Button;
use Bitrix\UI\Buttons\Icon;
use Bitrix\UI\Toolbar\Facade\Toolbar;

Toolbar::addButton(
    new Button([
        'text' => 'Импорт',
        'link' => '/orders/import/',
        'dataset' => [
            'toolbar-collapsed-icon' => Icon::DOWNLOAD,
        ],
    ])
);
```

```php
use Bitrix\UI\Buttons\Button;
use Bitrix\UI\Toolbar\ButtonLocation;
use Bitrix\UI\Toolbar\Facade\Toolbar;

Toolbar::deleteButtons(
    static function (Button $button, string $location): bool
    {
        return $location === ButtonLocation::RIGHT && $button->getText() === 'Настройки';
    }
);

Toolbar::shuffleButtons(
    static fn(array $buttons): array => array_reverse($buttons),
    ButtonLocation::RIGHT
);
```

## Антипаттерны

### ❌ Устаревшая константа FILTER_RIGHT
```php
// ПЛОХО
Toolbar::addButton($button, ButtonLocation::FILTER_RIGHT);
```
**Почему плохо:** константа `FILTER_RIGHT` устарела: она работает как синоним `AFTER_FILTER`, но закрепляет устаревшее имя в коде.
**Как надо:** использовать `ButtonLocation::AFTER_FILTER`.

### ❌ Кнопка без иконки в узкой панели
```php
// ПЛОХО: свернуть не получится
Toolbar::addButton(['text' => 'Экспорт', 'link' => '/orders/export/']);
```
**Почему плохо:** панель сворачивает до иконок только кнопки с иконкой; кнопка без иконки не свернется и может вытеснить остальные.
**Как надо:** задавать `icon` или `dataset` с ключом `toolbar-collapsed-icon`.

### ❌ shuffleButtons для AFTER_TITLE
```php
// ПЛОХО: метод поддерживает только RIGHT и AFTER_FILTER
Toolbar::shuffleButtons($callback, ButtonLocation::AFTER_TITLE);
```
**Почему плохо:** метод работает только для мест `RIGHT` и `AFTER_FILTER`; для других мест порядок не изменится.
**Как надо:** менять порядок только в поддерживаемых местах или добавлять кнопки в нужной последовательности.

## Исключения и legacy

- `ButtonLocation::FILTER_RIGHT` устарела и работает как синоним `AFTER_FILTER`; в новом коде используйте `AFTER_FILTER`.

## Чек-лист

- [ ] Вместо `FILTER_RIGHT` используется `AFTER_FILTER`?
- [ ] У сворачиваемой кнопки есть `icon` или `dataset` с `toolbar-collapsed-icon`?
- [ ] `shuffleButtons()` вызывается только для `RIGHT` и `AFTER_FILTER`?
- [ ] Функция-фильтр `deleteButtons()` возвращает `bool`?
- [ ] Кнопка передана объектом `Button` или массивом параметров?

## Связанные разделы

- @docs/ui/controls/toolbar.md — заголовок и устройство панели.
- @docs/ui/controls/buttons-php.md — параметры PHP-кнопок.
- @docs/ui/controls/toolbar-elements.md — фильтр и стандартные элементы.
