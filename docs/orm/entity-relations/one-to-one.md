---
title: "Связь 1:1: два поля Reference"
description: "Отношение «один к одному» в ORM: два поля Reference вместо Reference + OneToMany, обратная связь через то же поле внешнего ключа и уникальное ограничение."
ai_summary: "Связь 1:1 описывают двумя полями Reference: в каждой сущности своё поле, обратное использует тот же внешний ключ. Для настоящего 1:1 нужно уникальное ограничение на my_book.COVER_ID."
tags: [bitrix, d7, orm, relations, one-to-one, reference]
---

# Связь 1:1: два поля Reference

## Описание

Отношения 1:1 работают так же, как и 1:N, но с одним отличием: для доступа к
связи с обеих сторон в каждом классе описывают поле `Reference` вместо пары
`Reference + OneToMany`.

Рассмотрим пример, где у каждой книги есть уникальная обложка: одна книга может
иметь только одну обложку, и одна обложка принадлежит только одной книге. В
`BookTable` появляется поле `COVER_ID`, а связь `COVER` использует условие
`Join::on('this.COVER_ID', 'ref.ID')`. Обратное поле `BOOK` в `CoverTable`
использует то же поле `COVER_ID` из таблицы книг:
`Join::on('this.ID', 'ref.COVER_ID')`.

Чтобы каждая обложка соответствовала не более чем одной книге, создайте
уникальное ограничение для `my_book.COVER_ID`. Без него структура останется
формально 1:N.

## Границы

- Покрывает: связь 1:1 через два поля `Reference`, обратное условие `Join::on('this.ID', 'ref.COVER_ID')` и уникальное ограничение на `my_book.COVER_ID`.
- Не покрывает: связь 1:N и параметры самого поля `Reference`.
- Смежное — `@docs/orm/entity-relations/reference-relation.md` — параметры `Reference`; `@docs/orm/entity-relations/one-to-many.md` — отличие от 1:N.

## Как выбрать

- У записи ровно один партнер — по полю `Reference` в каждой сущности.
- Партнеров может быть несколько — пара `Reference` и `OneToMany`.

## Параметры

- `COVER_ID` — целочисленный внешний ключ в таблице книг.
- `Reference('COVER', CoverTable::class, Join::on('this.COVER_ID', 'ref.ID'))` —
  прямая связь.
- `Reference('BOOK', BookTable::class, Join::on('this.ID', 'ref.COVER_ID'))` —
  обратная связь.
- Уникальное ограничение на `my_book.COVER_ID` — гарантия 1:1.

## Пример

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\StringField;

class BookTable extends DataManager // Класс BookTable наследует DataManager для работы с данными
{
    // Метод для получения имени таблицы
    public static function getTableName()
    {
        return 'my_book'; // Имя таблицы, которая хранит данные о книгах
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля ID как первичного ключа с автозаполнением
            (new IntegerField('ID'))
                ->configurePrimary(true) // Устанавливает поле как первичный ключ
                ->configureAutocomplete(true), // Включает автозаполнение

            // Определение обязательного строкового поля TITLE
            (new StringField('TITLE'))
                ->configureRequired(true), // Устанавливает поле как обязательное

            // Определение целочисленного поля COVER_ID
            new IntegerField('COVER_ID')
            // Это поле может использоваться как ссылка на обложку книги
        ];
    }
}
```

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\StringField;

class CoverTable extends DataManager // Класс CoverTable наследует DataManager для работы с данными
{
    // Метод для получения имени таблицы
    public static function getTableName()
    {
        return 'my_cover'; // Имя таблицы, которая хранит данные об обложках
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля ID как первичного ключа с автозаполнением
            (new IntegerField('ID'))
                ->configurePrimary(true) // Устанавливает поле как первичный ключ
                ->configureAutocomplete(true), // Включает автозаполнение для поля

            // Определение строкового поля IMAGE_URL
            new StringField('IMAGE_URL')
            // Это поле хранит URL изображения обложки
        ];
    }
}
```

Для связи «один к одному» между таблицами `BookTable` и `CoverTable`
используется поле `Reference`.

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\Relations\Reference; // Импорт класса Reference для создания связей между таблицами
use Bitrix\Main\ORM\Fields\StringField;
use Bitrix\Main\ORM\Query\Join; // Импорт класса Join для определения условий соединения

class BookTable extends DataManager // Класс BookTable наследует DataManager для работы с данными
{
    public static function getTableName()
    {
        return 'my_book';
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля ID как первичного ключа с автозаполнением
            (new IntegerField('ID'))
                ->configurePrimary(true) // Устанавливает поле как первичный ключ
                ->configureAutocomplete(true), // Включает автозаполнение для поля

            // Определение обязательного строкового поля TITLE
            (new StringField('TITLE'))
                ->configureRequired(true), // Устанавливает поле как обязательное

            // Определение целочисленного поля COVER_ID
            new IntegerField('COVER_ID'),
            // Это поле используется как ссылка на обложку

            // Определение связи с таблицей CoverTable
            (new Reference(
                'COVER', // Имя связи
                CoverTable::class, // Класс таблицы, с которой устанавливается связь
                Join::on('this.COVER_ID', 'ref.ID') // Условие соединения: связывает COVER_ID с ID в CoverTable
            ))
                ->configureJoinType('inner') // Устанавливает тип соединения как внутреннее (inner join)
            // Это означает, что будут выбраны только те записи, у которых есть соответствующая обложка
        ];
    }
}
```

Чтобы получить книгу через обложку, добавьте обратное поле `Reference` в
`CoverTable`. Оно использует то же поле `COVER_ID` из таблицы книг:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\StringField;
use Bitrix\Main\ORM\Fields\Relations\Reference;
use Bitrix\Main\ORM\Query\Join;

class CoverTable extends DataManager
{
    public static function getTableName()
    {
        return 'my_cover';
    }

    public static function getMap()
    {
        return [
            (new IntegerField('ID'))
                ->configurePrimary(true)
                ->configureAutocomplete(true),
            new StringField('IMAGE_URL'),
            new Reference('BOOK', BookTable::class, Join::on('this.ID', 'ref.COVER_ID')),
        ];
    }
}
```

## Антипаттерны

### ❌ Описывать 1:1 как `Reference + OneToMany`
**Почему плохо:** для ORM это обычная связь 1:N: она не запрещает несколько
обложек у одной книги, и правило «одна обложка на книгу» не проверяется.
**Как надо:** использовать по полю `Reference` в каждой сущности и уникальное
ограничение на внешний ключ.

### ❌ Не создавать уникальное ограничение на `COVER_ID`
**Почему плохо:** без ограничения на уровне базы несколько книг смогут
ссылаться на одну обложку, и связь фактически станет 1:N.
**Как надо:** добавить unique index для `my_book.COVER_ID`.

### ❌ Ждать, что `createDbTable()` изменит существующую таблицу
**Почему плохо:** метод не добавляет поля в уже существующую таблицу; для
установленного модуля `COVER_ID` не появится.
**Как надо:** отдельно изменить схему базы данных и включить `CoverTable` в
список создаваемых таблиц при установке.

## Чек-лист

- [ ] В каждой из двух сущностей объявлено свое поле `Reference`?
- [ ] Обратная связь использует то же поле внешнего ключа?
- [ ] На внешний ключ `my_book.COVER_ID` создано уникальное ограничение?
- [ ] Схема существующей таблицы изменена отдельно, а не через `createDbTable()`?
- [ ] Связь не описана как пара `Reference` и `OneToMany`?

## Связанные разделы

- @docs/orm/entity-relations/reference-relation.md — параметры `Reference`.
- @docs/orm/entity-relations/one-to-many.md — отличие от 1:N.
- @docs/orm/orm-concepts/orm-and-entities.md — модель каталога книг.
