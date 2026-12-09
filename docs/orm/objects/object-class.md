---
title: "Класс объекта EO_Book и собственный класс"
description: "Класс объекта EO_Book и собственный класс: getObjectClass(), наследование EO_Book и ограничения на свойства primary, entity и dataClass."
ai_summary: "Каждый объект наследует EntityObject; для сущности Book генерируется EO_Book в том же пространстве имён. Свой класс наследуют от EO_Book и возвращают из getObjectClass(); свойства primary, entity и dataClass не переопределяют."
tags: [bitrix, d7, orm, object, eo, getobjectclass]
---

# Класс объекта EO_Book и собственный класс

## Описание

Каждый объект сущности наследует класс `Bitrix\Main\ORM\Objectify\EntityObject`.
Это означает, что у каждой сущности есть свой класс объектов, который создается
автоматически.

Для объекта сущности `Book` создается класс `EO_Book`. Он находится в том же
пространстве имен, что и класс `BookTable`, но вместо суффикса `Table` имеет
префикс `EO_` (сокращенно от `EntityObject`). Префикс `EO_` добавлен для
уникальности, чтобы предотвратить конфликты с существующими классами.

Если необходимо использовать собственное имя класса или добавить
дополнительный функционал, можно создать свой класс объекта и указать его в
методе `getObjectClass()`. Тогда `fetchObject` будет возвращать объекты вашего
класса. В своем классе можно добавлять функционал и переопределять методы.
Свойства с именами `primary`, `entity` и `dataClass` не рекомендуется описывать,
так как они уже используются базовым классом.

## Границы

- Покрывает: класс `EO_Book`, наследование `EntityObject`, `getObjectClass()` и служебные свойства `primary`, `entity`, `dataClass`.
- Не покрывает: создание объекта и генерацию классов `EO_*` по аннотациям.
- Смежное — `@docs/orm/objects/create-object.md` — создание объекта; `@docs/orm/annotations/generated-entity-classes.md` — генерация `EO_*`.

## Как выбрать

- Достаточно стандартного поведения — использовать `EO_Book`.
- Нужны свои методы — класс-наследник `EO_Book` и возврат его из `getObjectClass()`.

## Параметры

- `EO_<Entity>` — сгенерированный класс объекта.
- `getObjectClass()` — метод таблицы, возвращающий класс объекта.
- `primary`, `entity`, `dataClass` — служебные свойства базового класса.

## Пример

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/book.php
namespace SomePartner\MyBooksCatalog;

class Book extends EO_Book
{
    // Здесь можно добавить свои методы и функционал
}
```

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/booktable.php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;

class BookTable extends DataManager
{
    public static function getObjectClass()
    {
        return Book::class;
    }
    // ...
}
```

Метод `getObjectClass` определяет, что каждая запись из таблицы будет
представлена как объект класса `Book`.

## Антипаттерны

### ❌ Использовать `EO_Book` напрямую в `instanceof`, `new` и `::class`
```php
// ПЛОХО
if ($book instanceof EO_Book) { /* ... */ }
$copy = new EO_Book();
```
**Почему плохо:** при появлении своего класса `Book` такие проверки и создание
объектов перестают соответствовать реальному классу сущности.
**Как надо:** использовать обезличенные методы `BookTable::getObjectClass()`,
`BookTable::createObject()` и `BookTable::wakeUpObject()`.

### ❌ Создать свой класс, но не указать его в `getObjectClass()`
**Почему плохо:** ORM продолжит возвращать `EO_Book`, поэтому методы и
переопределения вашего класса не будут работать.
**Как надо:** вернуть `Book::class` из `BookTable::getObjectClass()`.

### ❌ Описывать свойства `primary`, `entity`, `dataClass`
**Почему плохо:** эти имена уже заняты базовым классом `EntityObject`;
собственное свойство конфликтует со служебным состоянием ORM.
**Как надо:** выбирать другие имена или использовать методы базового класса.

## Чек-лист

- [ ] Свой класс объекта указан в `getObjectClass()`?
- [ ] Код не использует `EO_Book` в `instanceof`, `new` и `::class`?
- [ ] Свойства `primary`, `entity` и `dataClass` не переопределены?
- [ ] `fetchObject()` возвращает объект своего класса?
- [ ] Класс объекта лежит в том же пространстве имен, что и `BookTable`?

## Связанные разделы

- @docs/orm/objects/objects-overview.md — объект и `fetchObject()`.
- @docs/orm/objects/create-object.md — создание объекта.
- @docs/orm/annotations/generated-entity-classes.md — генерация `EO_*`.
