---
title: "Действия строк и групповая панель в main.ui.grid"
description: "Меню действий строки в ключе actions и групповая панель ACTION_PANEL: SHOW_ROW_CHECKBOXES, SHOW_ACTION_PANEL, SHOW_SELECTED_COUNTER и проверка прав на сервере."
ai_summary: "Меню строки задают в ключе actions: пункт содержит text, href, onclick или вложенные пункты. Групповая панель задается ACTION_PANEL, а выбор строк включают SHOW_ROW_CHECKBOXES, SHOW_ACTION_PANEL и SHOW_SELECTED_COUNTER. Права и состояние записей проверяют на сервере."
tags: [bitrix, ui, grid, actions, php]
---

# Действия строк и групповая панель в main.ui.grid

## Описание

Меню строки задается в ключе `actions`. Пункт меню может содержать текст, ссылку `href`, JavaScript-обработчик `onclick` или вложенные пункты.

Групповая панель задается параметром `ACTION_PANEL`. Чтобы пользователь мог выбрать строки и увидеть панель, передайте параметры `SHOW_ROW_CHECKBOXES`, `SHOW_ACTION_PANEL` и `SHOW_SELECTED_COUNTER` со значением `true`.

Обработчики действий строки и групповых операций должны проверять права и состояние записей на сервере. Кнопка или пункт меню только запускают действие из интерфейса: они не являются защитой от повторной отправки запроса или подмены идентификаторов.

## Границы

- Покрывает: ключ `actions`, групповую панель `ACTION_PANEL`, параметры `SHOW_ROW_CHECKBOXES`, `SHOW_ACTION_PANEL`, `SHOW_SELECTED_COUNTER`, `TYPE` и `ONCHANGE`.
- Не покрывает: описание колонок и строк, сортировку и пагинацию.
- Смежное — `@docs/ui/main/grid-columns-and-rows.md` — ключи строки; `@docs/ui/main/grid.md` — вывод таблицы.

## Как выбрать

- Нужно действие у одной строки — пункт в `actions` с `href` или `onclick`.
- Нужны массовые операции — `ACTION_PANEL` вместе с `SHOW_ROW_CHECKBOXES` и `SHOW_SELECTED_COUNTER`.

## Параметры

- `actions` — массив пунктов меню строки. Пункт: `text`, `href`, `onclick`, вложенные `items`.
- `ACTION_PANEL` — описание групп и элементов панели: `GROUPS[].ITEMS[]`.
- `TYPE` — тип элемента панели, например `BUTTON`.
- `TEXT` — подпись кнопки.
- `ONCHANGE` — массив действий; `ACTION: 'CALLBACK'` с `DATA[].JS` выполняет JavaScript-код.
- `SHOW_ROW_CHECKBOXES` — флажки выбора строк.
- `SHOW_ACTION_PANEL` — показ групповой панели.
- `SHOW_SELECTED_COUNTER` — счетчик выбранных строк.

## Пример

```php
<?php

$row = [
    'id' => 42,
    'data' => [
        'ID' => 42,
        'TITLE' => 'Заказ на доставку',
    ],
    'actions' => [
        [
            'text' => 'Открыть',
            'onclick' => 'BX.SidePanel.Instance.open("/orders/42/");',
        ],
    ],
];
```

```php
<?php

$actionPanel = [
    'GROUPS' => [
        [
            'ITEMS' => [
                [
                    'TYPE' => 'BUTTON',
                    'TEXT' => 'Удалить',
                    'ONCHANGE' => [
                        [
                            'ACTION' => 'CALLBACK',
                            'DATA' => [
                                [
                                    'JS' => 'BX.UI.Notification.Center.notify({content: "Действие запущено"});',
                                ],
                            ],
                        ],
                    ],
                ],
            ],
        ],
    ],
];

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.grid',
    '',
    [
        'GRID_ID' => $gridId,
        'COLUMNS' => $columns,
        'ROWS' => $rows,
        'ACTION_PANEL' => $actionPanel,
        'SHOW_ACTION_PANEL' => true,
        'SHOW_ROW_CHECKBOXES' => true,
        'SHOW_SELECTED_COUNTER' => true,
    ]
);
```

## Антипаттерны

### ❌ Действие без проверки прав на сервере
```php
// ПЛОХО
'ACTION' => 'CALLBACK',
'DATA' => [['JS' => 'BX.ajax.runAction("orders.delete", {data: {id: rowId}});']],
```
**Почему плохо:** интерфейсная кнопка не защищает действие: запрос можно повторить с любым идентификатором напрямую.
**Как надо:** проверять права и состояние записи в экшене контроллера, а в интерфейсе только инициировать вызов.

### ❌ Идентификатор строки, зашитый в JS-строку
```php
// ПЛОХО
'onclick' => 'deleteOrder(' . $orderId . ')',
```
**Почему плохо:** значение подставляется в JavaScript без экранирования и ломает код при нестандартном значении.
**Как надо:** передавать идентификатор через data-атрибуты и читать его в обработчике.

### ❌ Групповая панель без выбора строк
```php
// ПЛОХО
'SHOW_ACTION_PANEL' => true,
```
**Почему плохо:** без `SHOW_ROW_CHECKBOXES` пользователь не может выбрать записи, и панель бесполезна.
**Как надо:** включать `SHOW_ROW_CHECKBOXES` и `SHOW_SELECTED_COUNTER` вместе с панелью.

## Чек-лист

- [ ] Для групповой панели включены `SHOW_ROW_CHECKBOXES` и `SHOW_SELECTED_COUNTER`?
- [ ] Права и состояние записи проверяются в экшене контроллера?
- [ ] Идентификатор строки передается через data-атрибуты, а не в JS-строку?
- [ ] Пункт меню использует `text` и `onclick`?
- [ ] `ACTION_PANEL` описывает `GROUPS[].ITEMS[]`?

## Связанные разделы

- @docs/ui/main/grid.md — вывод таблицы.
- @docs/ui/main/grid-columns-and-rows.md — ключи строки.
- @docs/ui/main/grid-filter-and-server-layer.md — связка таблицы с фильтром.
