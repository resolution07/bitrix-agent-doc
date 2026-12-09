---
title: "Компонент bitrix:search.page: страница результатов"
description: "Параметры компонента search.page: сортировка, число результатов, проверка дат, морфология, навигация и режимы кеширования."
ai_summary: "search.page показывает форму, результаты и навигацию по текущему сайту. DEFAULT_SORT задает сортировку rank или date, PAGE_RESULT_COUNT — размер страницы, CHECK_DATES исключает неактивные документы. Компонент начинает поиск при получении q или tags."
tags: [bitrix, search, components, search-page, pagination]
---

# Компонент bitrix:search.page: страница результатов

## Описание

`bitrix:search.page` — основной компонент публичной страницы поиска. Разместите его в файле публичной страницы, например `/search/index.php`. Компонент выводит поле запроса и выполняет поиск по текущему сайту, а также показывает ошибки запроса и постраничную навигацию.

Компонент начинает поиск, когда получает `q` или `tags` в HTTP-запросе. До первого запроса шаблон показывает только форму. Ошибку синтаксиса компонент помещает в `ERROR_CODE` и `ERROR_TEXT`, а стандартный шаблон выводит ее рядом с формой.

Передайте в `$APPLICATION->IncludeComponent()` три аргумента: имя компонента, имя шаблона (`clear`; пустая строка выберет `.default`) и массив параметров.

## Границы

- Покрывает: параметры `bitrix:search.page` — `DEFAULT_SORT`, `PAGE_RESULT_COUNT`, `CHECK_DATES`, `RESTART`, навигацию и кеш.
- Не покрывает: форму и область поиска, сортировку в PHP API.
- Смежное — `@docs/modules/search/components/search-form-and-scope.md`, `@docs/modules/search/search/sorting-and-results.md`.

## Как выбрать

- Нужна выдача по релевантности — `DEFAULT_SORT = rank`.
- Нужна выдача по новизне — `DEFAULT_SORT = date`.
- Нужно исключить неактивные документы — `CHECK_DATES = Y`.

## Параметры

- `DEFAULT_SORT` — начальная сортировка: `rank` по релевантности, `date` по новизне.
- `PAGE_RESULT_COUNT` — число результатов на странице. При нуле или отрицательном числе компонент использует `50`.
- `CHECK_DATES` — `Y` исключает неактивные на дату запроса документы, `N` отключает проверку.
- `USE_LANGUAGE_GUESS` — `Y` исправляет запрос в другой раскладке клавиатуры.
- `RESTART` — `Y` повторяет поиск без морфологии, если первый проход не нашел документов.
- `NO_WORD_LOGIC` — `Y` отключает разбор обычных слов как логических операторов.
- `USE_TITLE_RANK` — `Y` учитывает совпадение в заголовке при сортировке.
- `DISPLAY_TOP_PAGER`, `DISPLAY_BOTTOM_PAGER` — вывод навигации над и под результатами.
- `SHOW_WHERE` — `Y` выводит список областей поиска; без параметра список показывается.
- `SHOW_WHEN` — `Y` выводит поля периода; без параметра поля скрыты.
- `PAGER_SHOW_ALWAYS` — `Y` показывает навигацию всегда; по умолчанию `Y`.
- `CACHE_TYPE`, `CACHE_TIME` — режим и срок кеширования списка областей.

## Пример

Страница показывает по 20 результатов, сортирует их по релевантности и учитывает даты активности документов:

```php
<?php
require($_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php');

$APPLICATION->SetTitle('Поиск');

$APPLICATION->IncludeComponent(
    'bitrix:search.page',
    'clear',
    [
        'DEFAULT_SORT' => 'rank',
        'PAGE_RESULT_COUNT' => 20,
        'CHECK_DATES' => 'Y',
        'USE_LANGUAGE_GUESS' => 'Y',
        'RESTART' => 'Y',
        'NO_WORD_LOGIC' => 'N',
        'USE_TITLE_RANK' => 'Y',
        'SHOW_WHERE' => 'N',
        'SHOW_WHEN' => 'N',
        'DISPLAY_TOP_PAGER' => 'N',
        'DISPLAY_BOTTOM_PAGER' => 'Y',
        'PAGER_SHOW_ALWAYS' => 'N',
        'CACHE_TYPE' => 'A',
        'CACHE_TIME' => 3600,
    ]
);

require($_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php');
```

## Антипаттерны

### ❌ Расчет на `CACHE_TIME` как на кеш результатов запроса
**Почему плохо:** параметр кеширует данные для списка областей поиска, а сама выдача зависит от строки, фильтров и пользователя.
**Как надо:** учитывать зависимость выдачи от запроса и не считать этот кеш кешем всех результатов.

### ❌ Отключение `CHECK_DATES` без необходимости
**Почему плохо:** при `N` в выдачу попадают документы, неактивные на дату запроса, включая снятые с публикации материалы.
**Как надо:** оставлять `CHECK_DATES = Y`, если проект не требует показывать архивные документы осознанно.

## Чек-лист

- [ ] `CHECK_DATES` включен, если показ архива не нужен осознанно?
- [ ] `CACHE_TIME` не используется как кеш результатов запроса?
- [ ] `PAGE_RESULT_COUNT` задан явно, а не оставлен нулевым?
- [ ] Навигация настроена через `DISPLAY_TOP_PAGER` и `DISPLAY_BOTTOM_PAGER`?

## Связанные разделы

- @docs/modules/search/components/search-form-and-scope.md — форма и ограничение области.
- @docs/modules/search/components/cache-and-permissions.md — кеш и права.
- @docs/modules/search/search/sorting-and-results.md — сортировка в PHP API.
