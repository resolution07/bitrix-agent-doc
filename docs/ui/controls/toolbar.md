---
title: "Панель инструментов ui.toolbar: заголовок"
description: "Фасад Bitrix\\UI\\Toolbar\\Facade\\Toolbar: подключение модуля ui, заголовок страницы, методы setTitle, hideTitle, ширина, перенос и редактируемый заголовок."
ai_summary: "Панель инструментов выводит заголовок, кнопки, фильтр, звезду и копирование ссылки. Управляет ею фасад Toolbar из модуля ui, разметку выводит компонент bitrix:ui.toolbar. До первого вызова нужен Loader::includeModule('ui'). setTitle() меняет заголовок только в панели; HTML-теги удаляются."
tags: [bitrix, ui, toolbar, php, title]
---

# Панель инструментов ui.toolbar: заголовок

## Описание

Панель инструментов — верхняя строка страницы. Она выводит заголовок, кнопки действий, фильтр `main.ui.filter`, звезду избранного и кнопку копирования ссылки.

Панелью управляет фасад `Bitrix\UI\Toolbar\Facade\Toolbar` из модуля `ui`, а разметку выводит компонент `bitrix:ui.toolbar`. Используйте панель, когда странице нужны заголовок и действия в стандартном оформлении интерфейса Bitrix Framework. Кнопки для панели создают PHP-классы `Bitrix\UI\Buttons`.

Сначала код страницы наполняет панель через фасад, затем компонент выводит готовую разметку. Все панели страницы хранит менеджер `Bitrix\UI\Toolbar\Manager`. Панель по умолчанию имеет идентификатор `default-toolbar` — его же возвращает константа `Toolbar::DEFAULT_ID`.

Компонент откладывает отрисовку до конца сборки страницы. Поэтому фасад можно вызывать в любом месте кода после подключения пролога; порядок вызовов влияет только на порядок кнопок внутри одной группы.

Подключите модуль `ui` методом `Loader::includeModule('ui')` до первого вызова фасада, иначе автозагрузчик не найдет классы панели.

## Границы

- Покрывает: фасад `Bitrix\UI\Toolbar\Facade\Toolbar`, подключение модуля `ui`, заголовок и методы `setTitle()`, `hideTitle()`, ширины, переноса.
- Не покрывает: кнопки и их места, фильтр и стандартные элементы, компонент и JavaScript API.
- Смежное — `@docs/ui/controls/toolbar-buttons.md`, `@docs/ui/controls/toolbar-elements.md`.

## Как выбрать

- Нужны дополнительные элементы в заголовке — `addAfterTitleHtml()` или `addUnderTitleHtml()` вместо HTML в `setTitle()`.

## Параметры

| Метод | Описание |
| --- | --- |
| `setTitle(string $title)` | Задает заголовок панели |
| `getTitle($propertyName = false, $stripTags = false)` | Возвращает заголовок; `$propertyName` задает свойство страницы, `$stripTags = true` удаляет HTML-теги |
| `hideTitle()` / `hasTitle()` | Скрывает блок заголовка и сообщает, выводится ли он |
| `setTitleMinWidth(int $width)` / `getTitleMinWidth()` | Минимальная ширина заголовка; принимает только положительное целое число |
| `setTitleMaxWidth(int $width)` / `getTitleMaxWidth()` | Максимальная ширина заголовка |
| `setTitleNoShrink(bool $flag = true)` / `isTitleNoShrink()` | Запрещает сжимать блок заголовка |
| `enableMultiLineTitle()` / `disableMultiLineTitle()` / `isMultiLineTitleEnabled()` | Управляют переносом длинного заголовка |
| `addEditableTitle($defaultTitle = null)` | Добавляет к заголовку кнопку редактирования |
| `getDefaultEditableTitle()` / `hasEditableTitle()` | Возвращают заголовок редактора и признак включенного редактирования |

`setTitle()` переопределяет заголовок только в панели; заголовок вкладки браузера остается прежним. Шаблон панели удаляет из заголовка HTML-теги, поэтому передавайте обычный текст.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\UI\Buttons\Button;
use Bitrix\UI\Buttons\Color;
use Bitrix\UI\Toolbar\Facade\Toolbar;

if (!Loader::includeModule('ui'))
{
    return;
}

Toolbar::setTitle('Заказы');

Toolbar::addButton(
    new Button([
        'text' => 'Создать заказ',
        'color' => Color::PRIMARY,
        'link' => '/orders/edit/0/',
    ])
);
```

```php
use Bitrix\UI\Toolbar\Facade\Toolbar;

Toolbar::setTitle('Заказы за квартал');
Toolbar::setTitleMinWidth(200);
Toolbar::setTitleMaxWidth(600);
Toolbar::enableMultiLineTitle();
```

Редактируемый заголовок:

```php
Toolbar::setTitle($report->getName());
Toolbar::addEditableTitle('Новый отчет');
```

## Антипаттерны

### ❌ Фасад без подключения модуля ui
```php
// ПЛОХО: классы панели не найдутся
Toolbar::setTitle('Заказы');
```
**Почему плохо:** автозагрузчик не найдет классы панели, если модуль `ui` не подключен до первого вызова фасада.
**Как надо:** вызывать `Loader::includeModule('ui')` и проверять результат до работы с фасадом.

### ❌ HTML в заголовке панели
```php
// ПЛОХО: теги будут удалены
Toolbar::setTitle('Заказы <span class="count">12</span>');
```
**Почему плохо:** шаблон панели удаляет HTML-теги из заголовка, пользователь увидит только текст без оформления.
**Как надо:** передавать обычный текст, а дополнительные элементы выводить методами `addAfterTitleHtml()` или `addUnderTitleHtml()`.

### ❌ Ожидание сохранения редактируемого заголовка
```php
// ПЛОХО: заголовок изменится только на странице
Toolbar::addEditableTitle('Новый отчет');
```
**Почему плохо:** панель не сохраняет новый заголовок, она только меняет текст на странице.
**Как надо:** подписаться в JavaScript на событие `finishEditing` и отправить новый заголовок на сервер.

## Чек-лист

- [ ] `Loader::includeModule('ui')` вызван до первого вызова фасада?
- [ ] В `setTitle()` передан обычный текст без HTML-тегов?
- [ ] Ширины заголовка заданы положительными целыми числами?
- [ ] Сохранение редактируемого заголовка отправляется на сервер по `finishEditing`?
- [ ] Для многострочного заголовка вызван `enableMultiLineTitle()`?

## Связанные разделы

- @docs/ui/controls/toolbar-buttons.md — кнопки и их места в панели.
- @docs/ui/controls/toolbar-elements.md — фильтр, свой HTML и стандартные элементы.
- @docs/ui/controls/toolbar-js.md — компонент, несколько панелей и JavaScript API.
