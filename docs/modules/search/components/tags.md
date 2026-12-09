---
title: "Теги в компонентах: ввод и облако тегов"
description: "Компоненты bitrix:search.tags.input и bitrix:search.tags.cloud: параметры ввода тегов, облако тегов, кеш и переход к странице поиска."
ai_summary: "tags.input дополняет ввод тегами и требует NAME=tags. tags.cloud группирует теги и строит ссылки на поиск, используя URL_SEARCH, SORT, PAGE_ELEMENTS и PERIOD. Теги работают только для документов с полем TAGS в индексе."
tags: [bitrix, search, components, tags, tag-cloud]
---

# Теги в компонентах: ввод и облако тегов

## Описание

Теги работают только для документов, которые модуль-источник передал в поисковый индекс с полем `TAGS`. Теги можно передать самостоятельно или вместе с текстовым запросом.

`bitrix:search.tags.input` предлагает теги по введенному фрагменту. Поместите его внутрь GET-формы, которая ведет на страницу `bitrix:search.page`. `bitrix:search.tags.cloud` группирует теги и строит ссылки на страницу поиска; размер и цвет в стандартном шаблоне отражают частоту и дату изменения документов.

## Границы

- Покрывает: `bitrix:search.tags.input` и `search.tags.cloud`, параметры `NAME`, `URL_SEARCH`, `SORT`, `PAGE_ELEMENTS`, `PERIOD`.
- Не покрывает: передачу тегов при индексации и кеш компонентов.
- Смежное — `@docs/modules/search/quality/tags.md`, `@docs/modules/search/components/cache-and-permissions.md`.

## Как выбрать

- Нужен ввод тега в форме — `bitrix:search.tags.input`.
- Нужен список популярных тегов — `bitrix:search.tags.cloud`.
- Нужны только недавние теги — параметр `PERIOD` в облаке.

## Параметры

`bitrix:search.tags.input`:

- `NAME` — имя поля. Страница результатов читает теги из поля с именем `tags`.
- `VALUE` — строка с тегами через запятую или пустая строка.
- `SITE_ID` — ограничивает подсказки сайтом; константа `SITE_ID` содержит текущий сайт.
- `arrFILTER` и `arrFILTER_<код>` — ограничивают подсказки источниками.
- `PAGE_ELEMENTS` — число вариантов в списке, по умолчанию шаблона `10`.
- `SORT_BY_CNT` — `Y` ставит выше частые теги.

`bitrix:search.tags.cloud`:

- `SORT` — `NAME` по имени или `CNT` по частоте.
- `PAGE_ELEMENTS` — число тегов. Форма настроек предлагает `150`, прямой вызов без параметра использует `1000`.
- `PERIOD` — ограничение выборки числом дней; пустое значение снимает ограничение.
- `URL_SEARCH` — адрес страницы результатов. Компонент добавляет `tags`, если в адресе нет маркера `#TAGS#`.
- `TAGS_INHERIT` — `Y` сохраняет ранее выбранные теги при переходе.
- `CHECK_DATES` — `Y` исключает неактивные документы.
- `CACHE_TIME` — срок хранения кеша, по умолчанию `3600`.

## Пример

Форма отправляет выбранные теги на страницу поиска:

```php
<form action="/search/index.php" method="get">
    <?php
    $APPLICATION->IncludeComponent(
        'bitrix:search.tags.input',
        '',
        [
            'NAME' => 'tags',
            'VALUE' => (string)($_GET['tags'] ?? ''),
            'SITE_ID' => SITE_ID,
            'arrFILTER' => [
                'iblock_content',
            ],
            'arrFILTER_iblock_content' => [
                'all',
            ],
            'PAGE_ELEMENTS' => 10,
            'SORT_BY_CNT' => 'Y',
        ]
    );
    ?>
    <button type="submit">Найти по тегам</button>
</form>
```

Облако показывает до 50 тегов из документов, которые изменились за последние 30 дней:

```php
$APPLICATION->IncludeComponent(
    'bitrix:search.tags.cloud',
    '',
    [
        'SORT' => 'CNT',
        'PAGE_ELEMENTS' => 50,
        'PERIOD' => 30,
        'URL_SEARCH' => '/search/index.php',
        'TAGS_INHERIT' => 'Y',
        'CHECK_DATES' => 'Y',
        'CACHE_TYPE' => 'A',
        'CACHE_TIME' => 3600,
    ]
);
```

## Антипаттерны

### ❌ Компонент тегов без поля `TAGS` в документах
**Почему плохо:** теги строятся только по данным индекса, поэтому пустой набор тегов не даст подсказок и ссылок.
**Как надо:** передавать `TAGS` при индексации и обновлять документ при изменении тегов.

### ❌ Прямой вызов облака без `PAGE_ELEMENTS`
**Почему плохо:** без параметра компонент использует резервное значение `1000` и строит слишком большой список.
**Как надо:** задавать ограничение числа тегов явно.

## Чек-лист

- [ ] Документы индексируются с полем `TAGS`?
- [ ] У `tags.input` поле называется `tags`?
- [ ] У облака `PAGE_ELEMENTS` задан явно?
- [ ] `URL_SEARCH` указывает на страницу поиска?

## Связанные разделы

- @docs/modules/search/quality/tags.md — передача тегов и поиск по ним.
- @docs/modules/search/quality/tag-autocomplete.md — `CSearchTags::GetList()`.
- @docs/modules/search/components/cache-and-permissions.md — кеш компонентов.
