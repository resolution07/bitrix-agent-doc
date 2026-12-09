---
title: "Вывод навигации и большие таблицы"
description: "Компонент main.pagenavigation и его шаблоны, main.ui.grid, формирование URL методом addParams и навигация без COUNT для больших таблиц."
ai_summary: "Компонент main.pagenavigation получает объект навигации в NAV_OBJECT и выводит ссылки; шаблон admin единственный показывает счетчик и переключатель размера. Параметры SEF_MODE и SHOW_ALWAYS включаются только строкой Y или true. Для больших таблиц запрашивают на одну запись больше и задают приблизительное число записей, не включая allowAllRecords."
tags: [bitrix, pagination, main-pagenavigation, ui-grid, count]
---

# Вывод навигации и большие таблицы

## Описание

Чтобы вывести ссылки на страницы, передайте объект навигации в компонент `main.pagenavigation` через `NAV_OBJECT`.

```php
$APPLICATION->IncludeComponent('bitrix:main.pagenavigation', '.default', [
    'NAV_OBJECT' => $pagination,
    'SEF_MODE' => 'Y',    // включить ЧПУ
    'PAGE_WINDOW' => 5,   // сколько номеров страниц показать, например, … 2 3 4 5 6 …
    'SHOW_ALWAYS' => 'N', // если страница одна: Y — показать навигацию, N — скрыть
    'SHOW_COUNT' => 'Y',  // показывать информацию о количестве записей, например, 1–10 из 123
]);
```

В компоненте четыре системных шаблона: `.default` — обычный вид, `admin` — для административной части, `grid` — компактный для таблиц, `modern` — современный стиль. Только `admin` выводит счетчик записей и переключатель размера страницы; в остальных `SHOW_COUNT` на разметку не влияет, а список из `setPageSizes()` не выводится.

Компонент `main.ui.grid` выводит интерактивную таблицу и тоже принимает `NAV_OBJECT`, но исходные данные не ограничивает — `getLimit()` и `getOffset()` нужно применить к запросу самому.

## Границы

- Покрывает: `main.pagenavigation` и шаблоны `.default`, `admin`, `grid`, `modern`, `main.ui.grid`, параметры `SEF_MODE`, `SHOW_ALWAYS`, `SHOW_COUNT`, навигацию без COUNT.
- Не покрывает: настройку объекта `PageNavigation`, сборку URL через `addParams()`.
- Смежное — `@docs/cms-basics/page-navigation/overview.md`, `@docs/cms-basics/page-navigation/class-pagenavigation.md`.

## Как выбрать

- Нужен счетчик записей и переключатель размера — шаблон `admin`.
- Нужна интерактивная таблица — `main.ui.grid` с `NAV_OBJECT` и применением границ к запросу.
- Большая таблица без COUNT — выборка на одну запись больше, `SHOW_COUNT = 'N'`, `allowAllRecords(false)`.

## Параметры

Для собственного шаблона доступны методы объекта: `getRecordCount()`, `getPageCount()`, `getCurrentPage()`, `getPageSize()`, `allRecordsShown()`, `getPageSizes()`, `allRecordsAllowed()`, `getId()`, `getOffset()`, `getLimit()`. На последней неполной странице `getLimit()` возвращает размер страницы, а не число оставшихся записей.

## Пример

Навигация без COUNT: запрашивают на одну запись больше, а общее число задают приблизительно.

```php
use Bitrix\Main\UI\PageNavigation;
use Bitrix\Main\UserTable;

$pagination = new PageNavigation('users');
$pagination
    ->allowAllRecords(false)
    ->setPageSize(20)
    ->initFromUri()
;

$users = [];

$queryResult = UserTable::query()
    ->setOffset($pagination->getOffset())
    ->setLimit(
        $pagination->getLimit() + 1
    )
    ->exec()
;
foreach ($queryResult as $i => $user)
{
    if ($i === $pagination->getLimit())
    {
        break;
    }

    $users[] = $user;
}

$pagination->setRecordCount(
    $pagination->getOffset() + $queryResult->getSelectedRowsCount()
);
```

## Антипаттерны

### ❌ allowAllRecords(true) при навигации без COUNT
**Почему плохо:** посетитель может запросить `page-all`, тогда `getOffset()` вернет `0`, а `getLimit()` — `null`, пока число записей не задано. Ограничение не применится, и запрос выберет всю таблицу.
**Как надо:** для навигации без подсчета вызывать `allowAllRecords(false)` и скрывать общее число через `SHOW_COUNT = 'N'`.

### ❌ Значения y или 1 в SEF_MODE и SHOW_ALWAYS
**Почему плохо:** компонент сравнивает значения строго: `y` и `1` считаются выключенными, а `SHOW_COUNT` по умолчанию включен и выключается только `N` или `false`.
**Как надо:** передавать строку `Y`/`N` или логические `true`/`false`.

### ❌ Использование getLimit() как числа записей на странице
**Почему плохо:** на последней неполной странице ограничение больше фактического числа строк, и счетчик покажет неверное значение.
**Как надо:** брать фактическое число строк результата.

## Чек-лист

- [ ] `SEF_MODE` и `SHOW_ALWAYS` переданы строкой `Y`/`N` или логическим значением?
- [ ] Для навигации без COUNT вызывается `allowAllRecords(false)`?
- [ ] Запрос выбирает `getLimit() + 1` запись для определения следующей страницы?
- [ ] Число строк берется из результата, а не из `getLimit()`?
- [ ] `NAV_OBJECT` передан компоненту вывода?

## Связанные разделы

- @docs/cms-basics/page-navigation/overview.md — настройка объекта навигации.
- @docs/cms-basics/page-navigation/class-pagenavigation.md — контракты методов.
- @docs/performance/query-optimization/filters-and-pagination.md — оптимизация выборок с пагинацией.
