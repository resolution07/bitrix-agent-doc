---
title: "Подсказки поисковых фраз: bitrix:search.suggest.input"
description: "Компонент search.suggest.input: параметры NAME, VALUE, INPUT_SIZE, DROPDOWN_SIZE и связь с CSearchSuggest и страницей результатов."
ai_summary: "search.suggest.input подставляет фразы из набора CSearchSuggest и не ищет документы по мере ввода. Для связи со search.page задайте NAME=q. Подсказки появляются после вызова CSearchSuggest::SetResultCount() шаблоном страницы результатов."
tags: [bitrix, search, components, suggest, phrases]
---

# Подсказки поисковых фраз: bitrix:search.suggest.input

## Описание

Компонент `bitrix:search.suggest.input` подставляет фразы из отдельного набора данных `CSearchSuggest`. Он не читает статистику `CSearchStatistic` и не ищет документы по мере ввода. Подсказки помогают повторно использовать формулировки, которые уже встречались на сайте.

Обычно отдельный вызов не нужен: шаблоны `bitrix:search.form` и `bitrix:search.page` подключают компонент сами, когда параметр `USE_SUGGEST` равен `Y`. На странице результатов механизм также связывает фразу с областью поиска и числом найденных документов.

Подсказки появятся после того, как шаблон страницы результатов передаст фразу и число совпадений в `CSearchSuggest::SetResultCount()`. Если собственный шаблон не вызывает этот метод, одного включения статистики недостаточно.

## Границы

- Покрывает: `bitrix:search.suggest.input`, параметры `NAME`, `VALUE`, `INPUT_SIZE`, `DROPDOWN_SIZE` и связь с `CSearchSuggest`.
- Не покрывает: статистику поисковых фраз и параметры страницы результатов.
- Смежное — `@docs/modules/search/components/search-page.md`, `@docs/modules/search/quality/statistics.md`.

## Параметры

- `NAME` — имя поля формы. Для страницы `bitrix:search.page` используйте строку `q`.
- `VALUE` — текст, которым заполняется поле. Пустая строка оставляет поле незаполненным.
- `INPUT_SIZE` — размер поля в символах, по умолчанию `40`.
- `DROPDOWN_SIZE` — максимальное число подсказок, по умолчанию `10`.

Для связи с `bitrix:search.page` обязательно задайте `NAME = q`. Остальные параметры необязательны и меняют вид или наполнение подсказок.

## Пример

Включение подсказок на странице результатов и в форме:

```php
$APPLICATION->IncludeComponent(
    'bitrix:search.page',
    'clear',
    [
        'USE_SUGGEST' => 'Y',
        'PAGE_RESULT_COUNT' => 20,
    ]
);

$APPLICATION->IncludeComponent(
    'bitrix:search.form',
    'flat',
    [
        'PAGE' => '#SITE_DIR#search/index.php',
        'USE_SUGGEST' => 'Y',
    ]
);
```

Выполните запрос, затем начните вводить фразу в форме. Поле внутри страницы результатов использует хеш фильтра, а отдельная форма без хеша показывает накопленные варианты сайта.

## Антипаттерны

### ❌ Ожидание подсказок без `SetResultCount()`
**Почему плохо:** набор `CSearchSuggest` наполняется только при передаче фразы и числа результатов из шаблона страницы.
**Как надо:** использовать стандартный шаблон либо вызвать `CSearchSuggest::SetResultCount()` в собственном шаблоне.

### ❌ Использование `NAME`, отличного от `q`
**Почему плохо:** страница результатов не прочитает выбранную подсказку и поиск не выполнится.
**Как надо:** задавать `NAME = q` для связи с `bitrix:search.page`.

## Чек-лист

- [ ] `NAME` равен `q` для связи с `bitrix:search.page`?
- [ ] Шаблон вызывает `CSearchSuggest::SetResultCount()`?
- [ ] Подсказки не считаются поиском документов по мере ввода?
- [ ] `DROPDOWN_SIZE` ограничивает число подсказок осознанно?

## Связанные разделы

- @docs/modules/search/components/search-page.md — страница результатов.
- @docs/modules/search/quality/suggestions.md — хранение и срок жизни подсказок.
- @docs/modules/search/quality/statistics.md — статистика поисковых фраз.
