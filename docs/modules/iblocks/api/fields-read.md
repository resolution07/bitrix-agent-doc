---
title: "Чтение элементов и свойств через query и getList"
description: "Два способа выборки элементов, чтение базовых полей, одиночных и множественных свойств, файлов, фильтрация по SOURCE.VALUE."
ai_summary: "Элементы читают через query() с цепочкой setSelect/where/setOrder или через getList() с массивом параметров. Одиночное свойство возвращает объект значения, множественное — коллекцию getAll(), файл — PropertyValue. Для списка фильтруют по SOURCE.VALUE."
tags: [bitrix, iblock, elements, query, getlist]
---

# Чтение элементов и свойств через query и getList

## Описание

В D7 ORM элементы можно получить через `query()` или `getList()`. Оба способа
создают ORM-запрос, но принимают параметры в разном формате.

`$elementNewsClass::query()` строит запрос цепочкой методов `setSelect()`,
`where()`, `setOrder()` и `setLimit()`. Результат получают через `fetchObject()`
или `fetchCollection()`.

`$elementNewsClass::getList()` принимает `select`, `filter`, `order` и `limit`
одним массивом. Результат поддерживает `fetch()`, `fetchObject()`
и `fetchCollection()`.

`CIBlockElement::GetList()` — классический API с позиционными параметрами;
его используют в существующем коде на классическом API. Не смешивайте
параметры ORM-метода `getList()` и классического метода, несмотря на похожие
названия: методы относятся к разным слоям.

Базовые поля читают методами `getName()`, `getCode()`, `getActive()`,
`getIblockSectionId()`. Обычные свойства — через `get('AUTHOR')`, у списка
дополнительно `getItem()`. Множественное свойство возвращает коллекцию,
ее значения получают через `getAll()`. Файл возвращает `PropertyValue`
с методами `getValue()` и `getDescription()`.

## Границы

- Покрывает: выборку элементов через `query()` и `getList()`, чтение базовых полей, одиночных и множественных свойств, файлов, фильтр по `SOURCE.VALUE`.
- Не покрывает: создание и изменение элементов, данные highload-блоков.
- Создание — `@docs/modules/iblocks/api/elements-create.md`; highload — `@docs/modules/iblocks/api/highload.md`; оптимизация — `@docs/modules/iblocks/performance/selection.md`.

## Как выбрать

- Нужна цепочка условий — `query()`; нужен массив параметров — `getList()`.
- Одна запись — `fetchObject()` с `setLimit(1)`; список — `fetchCollection()`.
- Нужна фильтрация по варианту списка — `where('SOURCE.VALUE', $id)`.

## Параметры

- `setSelect()` / `select` — поля и свойства в результате.
- `where()` / `filter` — условия отбора.
- `setOrder()` / `order` — сортировка.
- `setLimit()` / `limit` — ограничение выборки.
- `fetchObject()`, `fetchCollection()`, `fetch()` — способы получения.

## Пример

```php
$element = $elementNewsClass::query()
    ->where('CODE', 'news-author-source')
    ->setLimit(1)
    ->fetchObject()
;

echo $element->get('AUTHOR')?->getValue(); // Светлана Пирогова

$source = $element->get('SOURCE');
if ($source)
{
    echo $source->getItem()->getValue(); // РИА Новости
    echo $source->getItem()->getXmlId(); // ria
}
```

Фильтрация по списку:

```php
$elements =
    $elementNewsClass::getList([
        'select' => ['ID', 'NAME', 'SOURCE'],
        'filter' => [
            '=ACTIVE' => 'Y',
            '=SOURCE.VALUE' => 1, // идентификатор значения свойства Источник
        ],
        'order' => ['DATE_ACTIVE_FROM' => 'DESC'],
        'limit' => 10,
    ])
        ->fetchCollection()
;
```

## Антипаттерны

### ❌ Фильтр по коду списочного свойства
```php
// ПЛОХО
->where('SOURCE', $sourceId)
```
**Почему плохо:** `SOURCE` — это связь, а не значение; сравнение идет
с сущностью значения, а не с идентификатором варианта.
**Как надо:** `->where('SOURCE.VALUE', $sourceId)`.

### ❌ Чтение свойства в цикле по элементам
**Почему плохо:** каждый `get()` по незагруженной связи порождает отдельный
запрос — классическая проблема N+1.
**Как надо:** добавлять свойства и связи в `setSelect()` заранее.

### ❌ `fetchObject()` для списка без `setLimit(1)`
**Почему плохо:** метод рассчитан на одну запись; при нескольких строках
поведение зависит от реализации и легко получить не первую запись.
**Как надо:** указывать `setLimit(1)` или использовать `fetchCollection()`.

## Чек-лист

- [ ] Перечислены ли свойства и связи в `setSelect()` заранее, без `get()` в цикле?
- [ ] Указан ли `setLimit(1)` при использовании `fetchObject()`?
- [ ] Фильтруется ли списочное свойство по `SOURCE.VALUE`, а не по `SOURCE`?
- [ ] Различаются ли параметры ORM-`getList()` и `CIBlockElement::GetList()` в одном вызове?

## Связанные разделы

- @docs/modules/iblocks/api/elements-create.md — создание элементов.
- @docs/modules/iblocks/api/highload.md — данные highload-блоков.
- @docs/modules/iblocks/performance/selection.md — оптимизация выборок.
