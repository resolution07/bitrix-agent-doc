---
title: "Получение коллекции и свой класс коллекции"
description: "fetchCollection() в ORM: как получить коллекцию объектов, зачем нужен свой класс-наследник EO_Book_Collection и метод getCollectionClass()."
ai_summary: "fetchCollection() выполняет запрос и возвращает объект класса коллекции. Без своего класса ORM использует заглушку EO_Book_Collection. Своя логика оформляется наследником, который указывают в getCollectionClass()."
tags: [bitrix, d7, orm, collection, fetchcollection]
---

# Получение коллекции и свой класс коллекции

## Описание

Метод `fetchCollection()` возвращает коллекцию объектов, которые соответствуют
запросу. Если в запросе не указан `select`, ORM добавляет выборку всех полей.
О построении запроса читайте в статье
[Выборка данных](../querying-data/getlist-basics.md).

После `fetchCollection()` ORM возвращает объект класса коллекции. Если свой класс
коллекции не задан, ORM использует сгенерированный класс-заглушку вида
`EO_Book_Collection`. Такой класс наследует
`Bitrix\Main\ORM\Objectify\Collection`, поэтому у него есть базовые методы
коллекции: `add()`, `getByPrimary()`, `fill()`, `save()`.

Если для коллекции нужна своя логика, создайте наследника сгенерированного
класса и укажите его в таблице через метод `getCollectionClass()`. Без этой
привязки ORM продолжит возвращать заглушку, и ваши методы окажутся недоступны.

## Границы

- Покрывает: `fetchCollection()`, сгенерированный класс `EO_Book_Collection` и привязку своего класса через `getCollectionClass()`.
- Не покрывает: перебор коллекции, генерацию классов `EO_*`.
- Смежное — `@docs/orm/collections/collections-overview.md`, `@docs/orm/annotations/generated-entity-classes.md`.

## Как выбрать

- Если своя логика не нужна — использовать заглушку `EO_Book_Collection`.
- Если нужны свои методы — наследник и привязка в `getCollectionClass()`.

## Параметры

- `fetchCollection()` — выполняет запрос и возвращает коллекцию.
- `EO_<Entity>_Collection` — сгенерированный класс коллекции-заглушки.
- `getCollectionClass()` — статический метод таблицы, возвращающий класс
  коллекции сущности.

## Пример

```php
namespace SomePartner\MyBooksCatalog;

class Books extends EO_Book_Collection
{
}
```

Затем укажите свой класс коллекции в таблице через метод `getCollectionClass()`.

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;

class BookTable extends DataManager
{
    public static function getCollectionClass()
    {
        return Books::class;
    }
}
```

## Антипаттерны

### ❌ Создать наследника, но не указать его в `getCollectionClass()`
```php
// ПЛОХО
class Books extends EO_Book_Collection
{
    public function getTitles(): array
    {
        // ...
    }
}
// BookTable не переопределяет getCollectionClass()
```
**Почему плохо:** ORM продолжает возвращать сгенерированную заглушку, поэтому
`getTitles()` у результата `fetchCollection()` не существует.
**Как надо:** вернуть `Books::class` из `BookTable::getCollectionClass()`.

### ❌ Править сгенерированный класс `EO_Book_Collection` вручную
**Почему плохо:** файл создаётся генератором аннотаций и будет перезаписан при
следующей генерации — логика потеряется.
**Как надо:** наследовать сгенерированный класс и указывать наследника в
`getCollectionClass()`.

## Чек-лист

- [ ] Свой класс коллекции указан в `getCollectionClass()`?
- [ ] Сгенерированный класс `EO_Book_Collection` не правится вручную?
- [ ] Наследник объявлен от сгенерированного класса?
- [ ] Без своего класса используется заглушка?

## Связанные разделы

- @docs/orm/collections/collections-overview.md — назначение коллекций.
- @docs/orm/querying-data/getlist-basics.md — параметры запроса.
- @docs/orm/annotations/generated-entity-classes.md — генерация классов `EO_*`.
- @docs/orm/objects/object-class.md — свой класс объекта.
