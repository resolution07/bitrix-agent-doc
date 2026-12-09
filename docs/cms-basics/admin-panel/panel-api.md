---
title: "API панели администрирования"
description: "Подключение панели через ShowPanel, добавление кнопок и контекстных меню методами AddPanelButton, AddPanelButtonMenu, AddIncludeAreaIcons и GetPopupLink."
ai_summary: "ShowPanel() подключает панель в шаблоне сайта сразу после тега body. AddPanelButton() добавляет кнопку с меню и подсказками, AddPanelButtonMenu() — пункт контекстного меню. Тулбар компонента строится через AddIncludeAreaIcons(), контекстное меню элемента — через GetEditAreaId/SetEditArea и AddEditAction/AddDeleteAction."
tags: [bitrix, admin-panel, api, buttons, component-toolbar]
---

# API панели администрирования

## Описание

Панель подключается в служебной области шаблона дизайна сайта сразу после тега `<body>` методом `ShowPanel()`. Набор кнопок зависит от прав пользователя, поэтому панель можно принудительно показывать группе или отдельным пользователям через опцию *Всегда показывать панель для пользователей*.

Кнопки добавляют методом `AddPanelButton()` в компоненте, на странице, в шаблоне сайта или через событие `OnBeforeProlog`. Пункт контекстного меню добавляют методом `AddPanelButtonMenu()` — по одному пункту за вызов.

Тулбар компонента (панель кнопок над компонентом) выводится в `component.php` методом `AddIncludeAreaIcons()`. Контекстное меню элемента списка привязывают к блоку через `id`, который возвращает `GetEditAreaId()`, а кнопки описывают методами `AddEditAction()` и `AddDeleteAction()`.

## Границы

- Покрывает: `ShowPanel()`, `AddPanelButton()`, `AddPanelButtonMenu()`, `AddIncludeAreaIcons()`, `GetPopupLink()`, `GetEditAreaId()`, `SetEditArea()`, `AddEditAction()`, `AddDeleteAction()`, `CIBlock::GetPanelButtons()`.
- Не покрывает: включение панели в интерфейсе и режим правки в публичной части.
- Смежное — `@docs/cms-basics/admin-panel/overview.md`; режим правки — `@docs/cms-basics/admin-panel/edit-mode.md`.

## Параметры

- `ShowPanel()` — подключает панель в шаблоне.
- `AddPanelButton($arButton, $bReplace)` — кнопка панели; `$bReplace` заменяет кнопку с совпадающим `ID`.
- `AddPanelButtonMenu($btnId, $arMenuItem)` — пункт контекстного меню кнопки.
- `AddIncludeAreaIcons($arIcons)` — кнопки тулбара компонента; вызывайте под проверкой `GetShowIncludeAreas()`.
- `GetPopupLink($arParams)` — JavaScript для открытия административной страницы в popup.
- `CIBlock::GetPanelButtons()` — HTML-кнопки управления элементами и разделами инфоблока.

## Пример

Кнопка панели с подсказкой и контекстным меню:

```php
<?php
$APPLICATION->AddPanelButton(
    [
        "ID" => "button_id", // Уникальный идентификатор кнопки
        "TEXT" => "Название кнопки",
        "TYPE" => "BIG", // BIG — большая кнопка, SMALL — маленькая
        "MAIN_SORT" => 100, // Сортировка среди групп кнопок
        "SORT" => 10, // Позиция в группе
        "HREF" => "url", // URL или Javascript:myFunction()
        "ICON" => "btn-icon", // CSS-класс иконки
        "SRC" => "/path/to/icon", // Путь к иконке
        "HINT" => [ // Всплывающая подсказка
            "TITLE" => "Заголовок подсказки", // Жирный заголовок
            "TEXT" => "Описание <b>с HTML-разметкой</b>" // Основной текст
        ],
        "HINT_MENU" => [ // Подсказка для контекстного меню
            "TITLE" => "Заголовок",
            "TEXT" => "Текст подсказки" // Поддерживается HTML
        ],
        "MENU" => [
            [ // Описание первого пункта меню
                "TEXT" => "Название пункта 1",
                "TITLE" => "Подсказка для пункта",
                "SORT" => 10, // Порядок сортировки
                "ICON" => "", // Иконка пункта
                "ACTION" => "javascript:code", // Javascript-код
                "DEFAULT" => true, // Пункт по умолчанию
                "MENU" => [] // Подменю
            ],
            [
                "SEPARATOR" => true, // Линия-разделитель между пунктами, не может иметь название
            ],
            [ // Описание второго пункта меню
                "TEXT" => "Название пункта 2",
                "TITLE" => "Подсказка для пункта 2",
                "SORT" => 20, // Порядок сортировки
                "ICON" => "bx-popup-item-wizard-icon", // Иконка пункта
                "ACTION" => "alert('Hello, World!')", // Javascript-код
            ],
        ]
    ],
    $bReplace = false // Заменить кнопку, если ID совпадает
);
?>
```

## Антипаттерны

### ❌ Вызов ShowPanel() вне шаблона сразу после `<body>`
**Почему плохо:** панель рассчитана на служебную область шаблона. В другом месте она ломает разметку или не подключает свои скрипты и стили.
**Как надо:** размещать `$APPLICATION->ShowPanel()` в служебной области шаблона дизайна сайта сразу после тега `<body>`.

### ❌ Добавление кнопки без уникального ID
**Почему плохо:** при совпадении `ID` система не различит кнопки, а `AddPanelButtonMenu()` привяжет меню не к той кнопке; замена через `$bReplace` затронет чужую кнопку.
**Как надо:** задавать уникальный `ID` каждой кнопке и передавать этот же идентификатор в `AddPanelButtonMenu()`.

### ❌ Безусловный вывод тулбара компонента
**Почему плохо:** кнопки редактирования появляются у всех посетителей, включая тех, кто не работает в режиме правки.
**Как надо:** оборачивать вывод в проверку `if ($APPLICATION->GetShowIncludeAreas())`.

## Чек-лист

- [ ] `ShowPanel()` вызван в шаблоне сразу после тега `<body>`?
- [ ] У каждой кнопки `AddPanelButton()` уникальный `ID`?
- [ ] `AddPanelButtonMenu()` получает тот же `ID`, что и кнопка?
- [ ] Тулбар компонента выводится под проверкой `GetShowIncludeAreas()`?
- [ ] Контекстное меню привязано к `id` из `GetEditAreaId()`?

## Связанные разделы

- @docs/cms-basics/admin-panel/overview.md — назначение панели и включение.
- @docs/cms-basics/admin-panel/edit-mode.md — режим правки в публичной части.
- @docs/framework/components/class-php.md — класс компонента и его методы.
