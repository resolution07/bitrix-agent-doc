---
title: "Объект SearchQuery"
description: "SearchQuery в ui.entity-selector: getQuery, getRawQuery, getQueryWords, isCacheable и setCacheable для серверного поиска провайдера."
ai_summary: "SearchQuery содержит поисковую строку, разобранные слова и флаг кеширования. Диалог создает объект и передает его в doSearch(SearchQuery $searchQuery, Dialog $dialog). getQuery возвращает нормализованную строку, getRawQuery — исходную, getQueryWords — слова. setCacheable(false) запрещает кешировать конкретный ответ."
tags: [bitrix, ui, entity-selector, providers, searchquery, php]
---

# Объект SearchQuery

## Описание

`SearchQuery` содержит поисковую строку, разобранные слова запроса и флаг кеширования. Диалог создает объект и передает его в `doSearch(SearchQuery $searchQuery, Dialog $dialog)`.

Используйте нормализованную строку из `getQuery()` для сравнения и поиска. Исходную строку из `getRawQuery()` применяйте, когда важны регистр или исходные пробелы, например для подсветки найденного текста.

## Границы

- Покрывает: `SearchQuery` — `getQuery()`, `getRawQuery()`, `getQueryWords()`, `isCacheable()` и `setCacheable()` в `doSearch()`.
- Не покрывает: настройку поиска в диалоге и создание элемента из поисковой строки.
- Смежное — `@docs/ui/entity-selector/data-providers-provider.md`: метод `doSearch()`.
- Смежное — `@docs/ui/entity-selector/dialog-search.md`: поиск в диалоге.

## Как выбрать

- Если строка нужна для сравнения и поиска — используйте `getQuery()`.
- Если важны регистр и исходные пробелы — используйте `getRawQuery()`.

## Параметры

| Метод | Что делает |
| --- | --- |
| `getQuery()` | Возвращает нормализованную поисковую строку |
| `getRawQuery()` | Возвращает исходную поисковую строку |
| `getQueryWords()` | Возвращает слова поискового запроса |
| `isCacheable()` | Возвращает `true`, если ответ можно кешировать |
| `setCacheable(bool $flag = true)` | Разрешает или запрещает кеширование текущего ответа |

## Пример

```php
use Bitrix\UI\EntitySelector\Dialog;
use Bitrix\UI\EntitySelector\SearchQuery;

public function doSearch(SearchQuery $searchQuery, Dialog $dialog): void
{
    $query = $searchQuery->getQuery();

    if (mb_strlen($query) < 3)
    {
        $searchQuery->setCacheable(false);
    }

    foreach ($this->findProjects($query) as $project)
    {
        $dialog->addItem(new Item([
            'id' => $project['ID'],
            'entityId' => 'project',
            'title' => $project['NAME'],
            'tabs' => 'projects',
        ]));
    }
}
```

## Антипаттерны

### ❌ Кеширование неполного результата
```php
// ПЛОХО: при уточнении строки повторный запрос не уйдет
public function doSearch(SearchQuery $searchQuery, Dialog $dialog): void
{
    // возвращены только первые 20 элементов
}
```
**Почему плохо:** диалог считает ответ полным и при следующем уточнении строки не обращается к серверу. Пользователь не увидит элементы за пределами первой выборки.
**Как надо:** вызывать `$searchQuery->setCacheable(false)`, если результат ограничен или неполный.

### ❌ Сравнение по `getRawQuery()` без нормализации

```php
$query = $searchQuery->getRawQuery();
```
**Почему плохо:** регистр и лишние пробелы дают разные результаты для одного и того же запроса.
**Как надо:** использовать `getQuery()` для поиска и `getRawQuery()` только для отображения.

### ❌ Игнорирование `getQueryWords()`

```php
$filter = ['%TITLE' => $searchQuery->getQuery()];
```
**Почему плохо:** поиск по всей строке не находит элементы, когда слова запроса расположены в разных полях.
**Как надо:** использовать слова запроса для составления условия выборки.

## Чек-лист

- [ ] Для поиска используется `getQuery()`, а не `getRawQuery()`?
- [ ] `setCacheable(false)` вызывается для неполной или ограниченной выдачи?
- [ ] Слова из `getQueryWords()` участвуют в условии выборки?
- [ ] `getRawQuery()` применяется только для отображения или подсветки?

## Связанные разделы

- @docs/ui/entity-selector/data-providers-provider.md — метод `doSearch()`.
- @docs/ui/entity-selector/dialog-search.md — поиск в диалоге.
- @docs/ui/entity-selector/data-providers-php-dialog.md — серверный `Dialog`.
