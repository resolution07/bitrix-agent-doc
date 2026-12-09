---
title: "Административное меню модуля"
description: "Файл menu.php в папке admin: массив пунктов с parent_menu, sort, text, title, url, icon и items_id, автоматический сбор меню из модулей."
ai_summary: "Модуль добавляет пункты в админ-меню файлом admin/menu.php, который возвращает массив. Пункт содержит parent_menu, sort, text, title, url, icon и items_id; тексты берут из языковых файлов. Система собирает меню из всех установленных модулей."
tags: [bitrix, modules, menu, admin, navigation]
---

# Административное меню модуля

## Описание

Модуль может добавлять пункты в административное меню. Для этого создают файл
`menu.php` в папке модуля с массивом пунктов меню.

Каждый пункт описывают полями:

- `parent_menu` — идентификатор родительского раздела меню, например
  `global_menu_services`;
- `sort` — порядок пункта среди соседей;
- `text` — отображаемый текст;
- `title` — всплывающая подсказка;
- `url` — адрес страницы; для админ-скриптов указывают имя обертки
  с параметром `lang`;
- `icon` — идентификатор иконки;
- `items_id` — идентификатор пункта для вложенных элементов.

Тексты рекомендуется хранить в языковом файле и получать через
`Loc::getMessage()`, иначе меню останется на одном языке.

Система автоматически собирает пункты меню из всех установленных модулей.
Если модуль не установлен или файл `menu.php` отсутствует, его пункты
в меню не появятся.

Пункт меню ведет на страницу административного скрипта. Поскольку файлы
из `/admin/` недоступны напрямую, в `url` указывают имя обертки
из `/bitrix/admin/`.

## Границы

- Покрывает: файл `admin/menu.php` — поля `parent_menu`, `sort`, `text`, `title`, `url`, `icon`, `items_id` и сбор меню из установленных модулей.
- Не покрывает: админ-скрипты и обертки, языковые файлы.
- Админ-скрипты — `@docs/modules/architecture/admin-scripts.md`; локализация — `@docs/modules/architecture/localization.md`.

## Как выбрать

- Пункт ведет на страницу модуля — указывать в `url` имя обертки из `/bitrix/admin/` с `?lang=`.
- Нужен перевод текста — брать строки через `Loc::getMessage()` из языкового файла.

## Параметры

- `parent_menu` — родительский раздел меню.
- `sort` — сортировка.
- `text`, `title` — текст и подсказка.
- `url` — адрес страницы с `lang`.
- `icon` — иконка.
- `items_id` — идентификатор для вложенности.

## Пример

```php
<?php
// Файл: /bitrix/modules/company.module/admin/menu.php

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

return [
    [
        'parent_menu' => 'global_menu_services',
        'sort' => 100,
        'text' => Loc::getMessage('COMPANY_MODULE_MENU_TITLE'),
        'title' => Loc::getMessage('COMPANY_MODULE_MENU_TOOLTIP'),
        'url' => 'company_module_my_page.php?lang=' . LANGUAGE_ID,
        'icon' => 'company_menu_icon',
        'items_id' => 'menu_company_module',
    ]
];
```

## Антипаттерны

### ❌ `url` на файл из `/bitrix/modules/.../admin/`
**Почему плохо:** папка закрыта от браузера, пункт меню ведет на ошибку.
**Как надо:** указывать имя обертки из `/bitrix/admin/`.

### ❌ Текст пункта без `Loc::getMessage()`
**Почему плохо:** меню нельзя локализовать, при смене языка текст
не меняется.
**Как надо:** хранить строки в языковом файле модуля.

### ❌ Отсутствие `lang` в `url`
**Почему плохо:** админ-страница откроется на языке по умолчанию,
а не на текущем языке интерфейса.
**Как надо:** добавлять `?lang=` . `LANGUAGE_ID`.

## Чек-лист

- [ ] `url` указывает на обертку в `/bitrix/admin/`?
- [ ] Файл `menu.php` возвращает массив пунктов?
- [ ] В `url` передан `?lang=` . `LANGUAGE_ID`?
- [ ] Тексты берутся через `Loc::getMessage()`?

## Связанные разделы

- @docs/modules/architecture/admin-scripts.md — админ-скрипты и обертки.
- @docs/modules/architecture/localization.md — языковые файлы.
- @docs/modules/architecture/admin-lists.md — страница списка.
