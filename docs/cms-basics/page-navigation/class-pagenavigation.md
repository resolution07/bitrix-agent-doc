---
title: "Класс PageNavigation: контракты методов"
description: "Методы \\Bitrix\\Main\\UI\\PageNavigation, обязательный порядок вызовов, размер страницы, число записей, номер страницы и расчет границ выборки."
ai_summary: "PageNavigation хранит номер страницы, размер и число записей и вычисляет offset и limit. Порядок вызовов важен: allowAllRecords, setPageSizes, setPageSize, setRecordCount, затем initFromUri. Нулевое число записей до initFromUri дает отрицательное смещение, поэтому перед расчетом границ проверяют getPageCount()."
tags: [bitrix, pagination, pagenavigation, initfromuri, offset]
---

# Класс PageNavigation: контракты методов

## Описание

Класс `\Bitrix\Main\UI\PageNavigation` рассчитывает границы выборки для постраничного вывода. Объект хранит номер текущей страницы, размер страницы и общее число записей, а по ним вычисляет смещение и ограничение для запроса.

Класс не обращается к базе данных и не выводит разметку. Он считает числа, которые разработчик передает в запрос и в компонент вывода, поэтому один и тот же объект подходит для ORM, для массива в памяти и для внешнего источника данных. Сеттеры возвращают сам объект, поэтому вызовы можно объединять в цепочку.

## Границы

- Покрывает: `\Bitrix\Main\UI\PageNavigation`, порядок вызовов, `setPageSize`, `setPageSizes`, `setRecordCount`, `initFromUri`, `getOffset`, `getLimit`, `getPageCount`.
- Не покрывает: вывод ссылок через `main.pagenavigation`, сборку URL методами `addParams` и `clearParams`.
- Смежное — `@docs/cms-basics/page-navigation/overview.md`, `@docs/cms-basics/page-navigation/links-and-admin.md`.

## Как выбрать

- Номер страницы приходит из адреса — `initFromUri()` после всех сеттеров.
- Номер страницы известен в коде — `setCurrentPage()` с проверкой по `getPageCount()`.

## Параметры

- `__construct($id)` — идентификатор навигации, совпадает с именем параметра в адресе; должен быть уникальным на странице.
- `initFromUri()` — читает номер страницы и размер из адреса; ничего не возвращает, поэтому завершает цепочку.
- `setPageSize($n)` / `getPageSize()` — текущий размер страницы, по умолчанию `20`; значение не проверяется по списку.
- `setPageSizes($sizes)` / `getPageSizes()` — разрешенные размеры; текущий размер не меняют.
- `setRecordCount($n)` / `getRecordCount()` / `getPageCount()` — общее число записей и число страниц; объект сам записей не считает.
- `setCurrentPage($n)` / `getCurrentPage()` — номер страницы вручную; значение не ограничивается числом страниц.
- `getOffset()` / `getLimit()` — смещение от нуля и ограничение выборки.
- `allowAllRecords($mode)` / `allRecordsAllowed()` / `allRecordsShown()` — разрешение и состояние показа всех записей.

## Пример

Правильный порядок вызовов:

```php
use Bitrix\Main\UI\PageNavigation;
use Bitrix\Main\UserTable;

$totalCount = UserTable::getCount();

$navigation = new PageNavigation('users');
$navigation
    ->allowAllRecords(false)
    ->setPageSizes([10, 20, 50])
    ->setPageSize(20)
    ->setRecordCount($totalCount)
    ->initFromUri()
;
```

Метод `initFromUri()` сначала ищет параметр запроса с именем навигации (`?users=page-3-size-20`), затем разбирает путь (`/company/users/page-3/size-20/`). Размер из адреса применяется только при наличии в списке `setPageSizes()`.

## Антипаттерны

### ❌ setPageSizes() и allowAllRecords(true) после initFromUri()
**Почему плохо:** на момент разбора адреса список размеров еще пуст, а режим не разрешен. Размер страницы из адреса не применится, `page-all` не включится.
**Как надо:** задавать все настройки до `initFromUri()`, а число записей — тоже до вызова, чтобы номер страницы ограничивался сверху.

### ❌ Расчет границ при нулевом числе записей
**Почему плохо:** при нуле записей до `initFromUri()` объект ограничит номер страницы нулем, и `getOffset()` вернет `-20` при размере страницы 20. Запрос с таким смещением выполнить нельзя.
**Как надо:** проверять `getPageCount() === 0` и пропускать выборку.

### ❌ setCurrentPage() с номером за пределами выборки
**Почему плохо:** метод не сверяет значение с числом страниц, поэтому смещение уходит за конец выборки и запрос возвращает пустой результат.
**Как надо:** проверять номер по `getPageCount()` самостоятельно.

## Чек-лист

- [ ] Все сеттеры и `setRecordCount()` вызваны до `initFromUri()`?
- [ ] Перед расчетом границ проверяется `getPageCount() === 0`?
- [ ] Номер страницы проверяется по `getPageCount()` после `setCurrentPage()`?
- [ ] Идентификатор навигации уникален на странице?
- [ ] `getOffset()` и `getLimit()` переданы в запрос, а не только в компонент?

## Связанные разделы

- @docs/cms-basics/page-navigation/overview.md — общий сценарий настройки.
- @docs/cms-basics/page-navigation/links-and-admin.md — формирование ссылок и AdminPageNavigation.
- @docs/cms-basics/page-navigation/reverse-navigation.md — обратная навигация.
