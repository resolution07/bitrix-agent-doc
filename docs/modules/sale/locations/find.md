---
title: "Поиск местоположения по коду и названию"
description: "Выборка местоположения через LocationTable, поиск по фразе через Finder, получение типа и построение иерархии родителей."
ai_summary: "Точный поиск выполняют через LocationTable::getList() с фильтром по CODE и языку названия. Пользовательский ввод обрабатывает Finder::find(), который использует поисковый индекс. Иерархию получают getPathToNodeByCode(), а тип — через TypeTable."
tags: [bitrix, sale, location, finder, hierarchy, orm]
---

# Поиск местоположения по коду и названию

## Описание

Класс `LocationTable` хранит структуру местоположения, а локализованные названия связаны с ним отдельно. Поэтому язык нужно учитывать и в выборке названия, и в поиске по пользовательскому вводу.

Если пользователь вводит часть названия, используйте `Bitrix\Sale\Location\Search\Finder`. Поиск через `LocationTable` по полю локализованного названия подходит для точных служебных запросов, но не заменяет поиск по фразе с учетом поискового индекса.

Результат поиска может содержать несколько одноименных городов. Не выбирайте первую запись автоматически: сохраните код того варианта, который пользователь выбрал вместе с регионом и страной.

## Границы

- Покрывает: `LocationTable::getList()`, `Finder::find()`, `TypeTable`, `getPathToNodeByCode()`, `getByCode()`, учет языка названия.
- Не покрывает: создание местоположения и заполнение свойств заказа.
- Смежное — `@docs/modules/sale/locations/order-properties.md`: создание и заполнение свойств; `@docs/modules/sale/locations/delivery.md`: ограничения доставки по местоположению.

## Как выбрать

- Если запрос точный и служебный — `LocationTable::getList()` с фильтром по `CODE`.
- Если ищется введенная пользователем фраза — `Finder::find()` с ограничением `limit`.

## Параметры

- `LocationTable::getList()` — выборка с `select`, `filter`, `limit`.
- `Finder::find()` — поиск по фразе; по умолчанию использует индекс и повторяет запрос без индекса, если ничего не найдено.
- `TypeTable::getList()` — тип узла: `CODE` и локализованное `NAME`.
- `LocationTable::getPathToNodeByCode($code, $params)` — цепочка родителей и найденный узел.
- `LocationTable::getByCode($code, $params)` — узел по коду.

Не передавайте в `PHRASE` символ `%`: метод удаляет его перед поиском. Ограничивайте число результатов.

## Пример

Точный поиск по коду:

```php
$location = LocationTable::getList([
    'select' => [
        'ID',
        'CODE',
        'TYPE_ID',
        'LOCATION_NAME' => 'NAME.NAME',
    ],
    'filter' => [
        '=CODE' => $locationCode,
        '=NAME.LANGUAGE_ID' => $languageId,
    ],
    'limit' => 1,
])->fetch();
```

Поиск по введенному названию:

```php
use Bitrix\Sale\Location\Search\Finder;

$phrase = 'Калининград'; // строка из пользовательского ввода
$languageId = LANGUAGE_ID;

$locations = Finder::find([
    'select' => [
        'ID',
        'CODE',
        'TYPE_ID',
        'NAME' => 'NAME.NAME',
    ],
    'filter' => [
        '=PHRASE' => $phrase,
        '=NAME.LANGUAGE_ID' => $languageId,
    ],
    'limit' => 10,
]);

$foundLocations = [];
while ($location = $locations->fetch())
{
    $foundLocations[] = $location;
}
```

Тип найденного узла:

```php
use Bitrix\Sale\Location\TypeTable;

$locationType = TypeTable::getList([
    'select' => [
        'ID',
        'CODE',
        'TYPE_NAME' => 'NAME.NAME',
    ],
    'filter' => [
        '=ID' => (int) $location['TYPE_ID'],
        '=NAME.LANGUAGE_ID' => $languageId,
    ],
    'limit' => 1,
])->fetch();
```

Иерархия родителей:

```php
$pathResult = LocationTable::getPathToNodeByCode(
    $locationCode,
    [
        'select' => [
            'ID',
            'CODE',
            'TYPE_ID',
            'LOCATION_NAME' => 'NAME.NAME',
        ],
        'filter' => [
            '=NAME.LANGUAGE_ID' => $languageId,
        ],
    ]
);

$locationPath = [];
while ($pathItem = $pathResult->fetch())
{
    $locationPath[] = $pathItem;
}
```

Используйте иерархию, когда нужно показать родительские уровни, проверить принадлежность региону или обработать вложенные местоположения.

## Антипаттерны

### ❌ Восстановление иерархии сравнением названий
**Почему плохо:** названия не уникальны и зависят от языка, цепочка родителей получится неверной.
**Как надо:** использовать `getPathToNodeByCode()` и поля `PARENT_ID`.

### ❌ `LocationTable` вместо `Finder` для поиска по фразе
**Почему плохо:** точное сравнение названия не учитывает поисковый индекс и частичное совпадение.
**Как надо:** `Finder::find()` с ограничением `limit`.

### ❌ Автоматический выбор первой найденной записи
**Почему плохо:** одноименные населенные пункты относятся к разным регионам, доставка и налоги рассчитаются по чужому региону.
**Как надо:** сохранять код выбранного пользователем варианта вместе с регионом и страной.

## Чек-лист

- [ ] Поиск по фразе пользователя выполняется через `Finder::find()` с `limit`?
- [ ] Точный служебный поиск использует `LocationTable` с фильтром по `CODE` и языку?
- [ ] Иерархия получается через `getPathToNodeByCode()`, а не сравнением названий?
- [ ] Первая найденная запись не выбирается автоматически при одноименных городах?
- [ ] В `PHRASE` не передается символ `%`?

## Связанные разделы

- @docs/modules/sale/locations/overview.md — адрес и регион заказа.
- @docs/modules/sale/locations/order-properties.md — создание и заполнение свойств.
- @docs/modules/sale/locations/delivery.md — ограничения доставки по местоположению.
