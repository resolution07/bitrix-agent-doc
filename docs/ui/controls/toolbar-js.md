---
title: "Компонент панели и JavaScript API"
description: "Компонент bitrix:ui.toolbar и BX.UI.ToolbarManager: параметры TOOLBAR_ID, несколько панелей через Manager, методы панели и события заголовка."
ai_summary: "Обычная страница только настраивает панель фасадом; компонент bitrix:ui.toolbar подключают для своего шаблона, админки или второй панели. Параметры: TOOLBAR_ID, FAVORITES_URL, FAVORITES_TITLE_TEMPLATE. В JavaScript панель доступна через BX.UI.ToolbarManager, события beforeStartEditing, startEditing и finishEditing."
tags: [bitrix, ui, toolbar, javascript, component, events]
---

# Компонент панели и JavaScript API

## Описание

Шаблоны Битрикс24 уже подключают компонент, поэтому обычная страница только настраивает панель через фасад. Компонент подключают сами, если пишут свой шаблон сайта, страницу административного раздела или вторую панель на странице.

## Границы

- Покрывает: компонент `bitrix:ui.toolbar`, параметры `TOOLBAR_ID`, `FAVORITES_URL`, `FAVORITES_TITLE_TEMPLATE`, `Manager` и `BX.UI.ToolbarManager`.
- Не покрывает: заголовок, кнопки, фильтр и стандартные элементы панели.
- Смежное — `@docs/ui/controls/toolbar.md`, `@docs/ui/controls/toolbar-buttons.md`.

## Как выбрать

- Обычная страница в шаблоне Битрикс24 — только фасад; свой шаблон, админка или вторая панель — компонент.
- Нужна вторая панель — `Manager::createToolbar()`: фасад работает только с `default-toolbar`.

## Параметры

```php
$APPLICATION->IncludeComponent('bitrix:ui.toolbar', '', []);
```

| Параметр | Тип | Описание |
| --- | --- | --- |
| `TOOLBAR_ID` | `string` | Идентификатор панели. По умолчанию `default-toolbar` — панель фасада |
| `FAVORITES_URL` | `string` | Адрес страницы для звезды избранного. По умолчанию свойство `FavoriteUrl`, затем адрес текущей страницы |
| `FAVORITES_TITLE_TEMPLATE` | `string` | Шаблон названия пункта в левом меню. По умолчанию свойство `FavoriteTitleTemplate` |

Для административного раздела подключают шаблон `admin`:

```php
$APPLICATION->IncludeComponent('bitrix:ui.toolbar', 'admin', []);
```

Страницу в слайдере оборачивает `bitrix:ui.sidepanel.wrapper`; панель он выводит по умолчанию. На панель влияют параметры обертки: `HIDE_TOOLBAR` (убирает панель, `true` или `'Y'`), `PLAIN_VIEW` (слайдер без отступов и панели), `USE_UI_TOOLBAR` (включает панель принудительно), `USE_UI_TOOLBAR_MARGIN` (`false` убирает левый отступ), `UI_TOOLBAR_FAVORITES_URL` и `UI_TOOLBAR_FAVORITES_TITLE_TEMPLATE`. Когда компонент выводит панель, он убирает у нее кнопку фокус-режима.

Вторую панель создают через менеджер: фасад работает только с панелью по умолчанию, поэтому дополнительную настраивают через объект. `Manager::createToolbar($id, $options)` создает панель (идентификатор обязателен, с пустой строкой — `ArgumentException`), `getToolbarById($id)` возвращает панель или `null`.

В JavaScript панель регистрируется в `BX.UI.ToolbarManager`: `getDefaultToolbar()` возвращает панель фасада, `get('orders_report_toolbar')` — панель по идентификатору; если панели нет, оба метода возвращают `null`. Методы панели: `getId()`, `getButtons()`, `getButton(id)`, `setTitle(title)`, `getContainer()`, `getRightButtonsContainer()`, `getTitleEditor()`.

## Пример

```php
<?php

use Bitrix\UI\Toolbar\ButtonLocation;
use Bitrix\UI\Toolbar\Manager;

$toolbar = Manager::getInstance()->createToolbar('orders_report_toolbar', []);
$toolbar->setTitle('Отчет по заказам');
$toolbar->addButton(
    [
        'text' => 'Выгрузить',
        'link' => '/orders/report/export/',
    ],
    ButtonLocation::RIGHT
);

$APPLICATION->IncludeComponent('bitrix:ui.toolbar', '', [
    'TOOLBAR_ID' => 'orders_report_toolbar',
]);
```

```js
const toolbar = BX.UI.ToolbarManager.getDefaultToolbar();
const button = toolbar?.getButton('orders-refresh');

if (button)
{
    button.setWaiting(true);
}
```

```js
const toolbar = BX.UI.ToolbarManager.getDefaultToolbar();

toolbar.subscribe('finishEditing', (event) => {
    const { updatedTitle } = event.getData();

    BX.ajax.runAction('mycompany:report.rename', {
        data: {
            id: reportId,
            title: updatedTitle,
        },
    });
});
```

События панели: `beforeStartEditing` (вызов `preventDefault()` отменяет редактирование), `startEditing` и `finishEditing` (данные содержат `updatedTitle`). Кнопка отмены возвращает прежний заголовок и не вызывает `finishEditing`. Для глобальной подписки используется полное имя, например `BX.UI.Toolbar:finishEditing`.

## Антипаттерны

### ❌ Клиентское создание панели с занятым идентификатором
```js
// ПЛОХО: завершится ошибкой
BX.UI.ToolbarManager.create('default-toolbar');
```
**Почему плохо:** идентификатор панели уникален, а панель уже создана на сервере; метод `create()` с занятым идентификатором завершается ошибкой.
**Как надо:** создавать панель в PHP, а в JavaScript получать готовый объект через `getDefaultToolbar()` или `get()`.

### ❌ getButton() без уникального идентификатора
```php
// ПЛОХО: кнопку не найти по id
Toolbar::addButton(new Button(['text' => 'Обновить']));
```
**Почему плохо:** `getButton(id)` ищет кнопку по уникальному идентификатору; без `setUniqId()` кнопка в JavaScript недоступна.
**Как надо:** задавать идентификатор: `$button->setUniqId('orders-refresh');`.

### ❌ Ожидание нескольких панелей от фасада
```php
// ПЛОХО: фасад всегда работает с панелью default-toolbar
Toolbar::setTitle('Отчет');
```
**Почему плохо:** фасад передает вызовы только панели по умолчанию, поэтому заголовок попадет не в дополнительную панель.
**Как надо:** настраивать дополнительную панель через объект из `Manager::createToolbar()`.

## Чек-лист

- [ ] Панель создается в PHP, а не через `create()` с занятым идентификатором?
- [ ] Дополнительная панель настраивается через объект из `Manager::createToolbar()`?
- [ ] У кнопки задан `setUniqId()` для поиска через `getButton(id)`?
- [ ] `TOOLBAR_ID` совпадает с идентификатором созданной панели?
- [ ] Для глобальной подписки используется полное имя события?

## Связанные разделы

- @docs/ui/controls/toolbar.md — заголовок и устройство панели.
- @docs/ui/controls/toolbar-buttons.md — кнопки панели.
- @docs/ui/controls/toolbar-elements.md — фильтр и стандартные элементы.
