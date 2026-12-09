---
title: "Создание нового объекта ORM"
description: "Создание объекта ORM: прямое new Book(), фабрика BookTable::createObject(), значения по умолчанию и аргумент false для их отключения."
ai_summary: "Новый объект создают напрямую (new Book(), new EO_Author()) или фабрикой BookTable::createObject(). Фабрика применяет значения по умолчанию из getMap(); чтобы их отключить, передают false в конструктор."
tags: [bitrix, d7, orm, object, createobject, new]
---

# Создание нового объекта ORM

## Описание

Есть два способа создания новых объектов. Первый — прямое создание объекта:
`new \SomePartner\MyBooksCatalog\Book()` или `new EO_Author()`. Этот способ
подходит как для стандартных классов с префиксом `EO_`, так и для собственных
классов. Если вы сначала использовали стандартный класс, а затем создали свой,
переписывать код не нужно — обратная совместимость сохранится: системный класс с
префиксом `EO_` станет алиасом вашему классу.

Второй способ — фабрика сущности: `BookTable::createObject()`. В новом объекте
автоматически устанавливаются значения по умолчанию, описанные в маппинге
`getMap`. Для создания объекта без этих значений следует передать соответствующий
аргумент в конструктор — `false`.

Состояние значений меняется аналогично редактированию. До сохранения значения
считаются текущими, после сохранения в базе данных переходят в статус актуальных.

## Границы

- Покрывает: создание объекта через `new Book()`, `new EO_Author()`, `BookTable::createObject()` и аргумент `false` для отключения значений по умолчанию.
- Не покрывает: сохранение объекта и класс объекта `EO_Book`.
- Смежное — `@docs/orm/objects/save-object.md` — сохранение объекта; `@docs/orm/objects/object-class.md` — класс объекта.

## Как выбрать

- Нужны значения по умолчанию из `getMap()` — `createObject()` или `new Book()`.
- Значения по умолчанию мешают — передать `false` в конструктор.

## Параметры

- `new Book()` — прямое создание объекта собственного класса.
- `new EO_Author()` — создание объекта сгенерированного класса.
- `BookTable::createObject()` — фабрика с применением значений по умолчанию.
- `createObject(false)` или `new Book(false)` — объект без значений по умолчанию.

## Пример

1. Прямое создание объекта.

```php
$newBook = new \SomePartner\MyBooksCatalog\Book();
$newBook->setTitle('New title');
$newBook->setIsbn('9780321127426'); // ISBN — обязательное поле
$newBook->save();

$newAuthor = new \SomePartner\MyBooksCatalog\EO_Author();
$newAuthor->setName('Some name');
$newAuthor->save();
```

2. Использование фабрики сущности.

```php
$newBook = \SomePartner\MyBooksCatalog\BookTable::createObject();
$newBook->setTitle('New title');
$newBook->setIsbn('9780321127426');
$newBook->save();
```

Для создания объекта без значений по умолчанию:

```php
$newBook = new \SomePartner\MyBooksCatalog\Book(false);
$newBook = \SomePartner\MyBooksCatalog\BookTable::createObject(false);
```

## Антипаттерны

### ❌ Забыть обязательные поля
```php
// ПЛОХО
$newBook = BookTable::createObject();
$newBook->setTitle('New title');
$newBook->save(); // ISBN обязателен
```
**Почему плохо:** валидатор отклонит сохранение, и запись не появится в базе;
без проверки результата ошибка останется незамеченной.
**Как надо:** заполнять обязательные поля (`setIsbn()`) и проверять результат
`save()`.

### ❌ Отключать значения по умолчанию, не осознавая последствий
```php
// ПЛОХО
$newBook = BookTable::createObject(false);
```
**Почему плохо:** объект не получит значения из `getMap()`, поэтому поля,
рассчитывающие на default, останутся пустыми.
**Как надо:** передавать `false` только если defaults действительно мешают, и
явно заполнять нужные поля.

## Чек-лист

- [ ] Объект создан через `new Book()` или `BookTable::createObject()`?
- [ ] Обязательные поля заполнены перед `save()`?
- [ ] `false` передан осознанно и нужные поля заполнены явно?
- [ ] Результат `save()` проверяется?
- [ ] Сгенерированный класс `EO_*` не используется там, где есть свой класс?

## Связанные разделы

- @docs/orm/objects/object-class.md — класс объекта и `getObjectClass()`.
- @docs/orm/objects/save-object.md — сохранение объекта.
- @docs/orm/entity-operations/crud-add.md — добавление через `add()`.
