---
title: "Форма поиска и область поиска компонентов"
description: "Компонент search.form, параметр PAGE, а также постоянные и выбираемые области поиска: arrFILTER, FILTER_NAME, arrWHERE, SHOW_WHEN."
ai_summary: "search.form отправляет q на страницу результатов и поддерживает маркер #SITE_DIR#. arrFILTER задает постоянную область, FILTER_NAME передает условия через глобальную переменную, arrWHERE дает посетителю выбор области. Смешивать два способа ограничения не нужно."
tags: [bitrix, search, components, form, filter]
---

# Форма поиска и область поиска компонентов

## Описание

Компонент `bitrix:search.form` нужен, если поле поиска должно оставаться доступным вне страницы результатов: в шапке, боковой панели или другом общем блоке. Форма отправляет GET-запрос с полем `q`, поэтому дополнительный обработчик не нужен.

`bitrix:search.page` поддерживает постоянное ограничение и выбор посетителя. Эти настройки решают разные задачи: `arrFILTER` ограничивает каждый запрос, а `arrWHERE` только добавляет варианты в список, который видит посетитель.

## Границы

- Покрывает: `bitrix:search.form`, параметры `PAGE`, `USE_SUGGEST`, `arrFILTER`, `FILTER_NAME`, `arrWHERE`, `SHOW_WHEN`.
- Не покрывает: параметры страницы результатов и фильтры `CSearch` в PHP.
- Смежное — `@docs/modules/search/components/search-page.md`, `@docs/modules/search/search/search-scope.md`.

## Как выбрать

- Область фиксирована для всех запросов — `arrFILTER`.
- Область зависит от данных страницы — `FILTER_NAME` с глобальной переменной.
- Посетитель должен выбрать область — `arrWHERE` вместе с `SHOW_WHERE`.

## Параметры

- `PAGE` — адрес страницы с `bitrix:search.page`, поддерживает маркер `#SITE_DIR#`.
- `USE_SUGGEST` — `Y` заменяет поле на `bitrix:search.suggest.input` в шаблонах `.default` и `flat`.
- `arrFILTER` — массив кодов источников, которые разрешены в каждом запросе. Для инфоблоков код строится как `iblock_<тип_инфоблока>`.
- `arrFILTER_<код источника>` — связанный параметр с идентификаторами источников или значением `all`.
- `FILTER_NAME` — имя глобальной переменной с массивом условий `CSearch`. Имя должно начинаться с латинской буквы или подчеркивания.
- `SHOW_WHERE` — `Y` добавляет в форму список областей поиска.
- `arrWHERE` — варианты списка областей, например `iblock_content` или `forum`.
- `SHOW_WHEN` — `Y` добавляет поля начала и конца периода. Компонент принимает только даты в формате текущего сайта.

## Пример

Форма в общем шаблоне:

```php
$APPLICATION->IncludeComponent(
    'bitrix:search.form',
    'flat',
    [
        'PAGE' => '#SITE_DIR#search/index.php',
        'USE_SUGGEST' => 'N',
    ]
);
```

Постоянная область поиска по инфоблокам `3` и `7` типа `content`:

```php
$APPLICATION->IncludeComponent(
    'bitrix:search.page',
    'clear',
    [
        'arrFILTER' => [
            'iblock_content',
        ],
        'arrFILTER_iblock_content' => [
            3,
            7,
        ],
        'SHOW_WHERE' => 'N',
        'PAGE_RESULT_COUNT' => 20,
        'CACHE_TYPE' => 'A',
        'CACHE_TIME' => 3600,
    ]
);
```

Область через глобальную переменную, когда она зависит от данных страницы:

```php
$iblockId = 3;

$GLOBALS['searchSectionFilter'] = [
    'MODULE_ID' => 'iblock',
    'PARAM1' => 'content',
    'PARAM2' => $iblockId,
];

$APPLICATION->IncludeComponent(
    'bitrix:search.page',
    'clear',
    [
        'FILTER_NAME' => 'searchSectionFilter',
        'SHOW_WHERE' => 'N',
        'PAGE_RESULT_COUNT' => 20,
    ]
);
```

## Антипаттерны

### ❌ Перенос параметров HTTP-запроса в `FILTER_NAME` без проверки
**Почему плохо:** произвольные ключи и значения запроса меняют область поиска и могут расширить доступ к данным.
**Как надо:** формировать фильтр из проверенных значений, затем передавать имя глобальной переменной в компонент.

### ❌ Одновременное ограничение одного источника через `arrFILTER` и `FILTER_NAME`
**Почему плохо:** компонент применит оба набора условий, и выдача сузится непредсказуемо.
**Как надо:** выбрать один способ ограничения области.

## Чек-лист

- [ ] Область ограничена одним способом: `arrFILTER` или `FILTER_NAME`?
- [ ] Фильтр в `FILTER_NAME` собран из проверенных значений?
- [ ] `PAGE` указывает на страницу с `bitrix:search.page`?
- [ ] `SHOW_WHEN` получает даты в формате текущего сайта?

## Связанные разделы

- @docs/modules/search/components/search-page.md — страница результатов.
- @docs/modules/search/search/search-scope.md — фильтры `CSearch`.
- @docs/modules/search/components/suggest-input.md — подсказки в форме.
