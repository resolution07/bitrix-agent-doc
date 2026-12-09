---
title: "Связь N:M: поле ManyToMany"
description: "Отношение «многие ко многим» через ManyToMany: configureTableName, промежуточная таблица, автоматическая сущность-посредник и её карта полей."
ai_summary: "ManyToMany($name, $peerClass) создаёт связь N:M и скрытую сущность для промежуточной таблицы. Имя таблицы задаёт configureTableName(), но саму таблицу создаёт установщик или SQL."
tags: [bitrix, d7, orm, relations, manytomany, mediator]
---

# Связь N:M: поле ManyToMany

## Описание

Для описания отношения «многие ко многим» используется поле `ManyToMany`,
которое автоматически создает временную сущность для работы с промежуточной
таблицей. Эта сущность скрыта от пользователя, но позволяет добавлять, удалять и
обновлять связи.

В конструктор `ManyToMany` передаются название поля и класс партнерской
сущности. Для простых отношений достаточно вызвать метод `configureTableName` и
указать имя таблицы, в которой хранятся связующие данные.

Если кроме первичных ключей исходных сущностей есть дополнительные данные,
используйте вместо поля `ManyToMany` тип `OneToMany`. `ManyToMany` не
предоставляет доступ к вспомогательным полям промежуточной таблицы.

Метод `configureTableName()` задает имя промежуточной таблицы, но не создает ее
в базе данных. Установщик модуля создает ее через
`getMediatorEntity()->createDbTable()`. Если таблица не создается установщиком,
создайте ее отдельно.

## Границы

- Покрывает: поле `ManyToMany($name, $peerEntity)`, `configureTableName()`, `configureJoinType()` и создание таблицы через `getMediatorEntity()->createDbTable()`.
- Не покрывает: устройство промежуточной сущности и связь N:M с дополнительными полями.
- Смежное — `@docs/orm/entity-relations/many-to-many-mediator.md` — устройство посредника; `@docs/orm/entity-relations/many-to-many-extra-data.md` — связь с данными.

## Как выбрать

- В связи только первичные ключи — `ManyToMany` с `configureTableName()`.
- Есть вспомогательные поля — сущность-посредник и связь `OneToMany`.

## Параметры

- `$name` — имя свойства для доступа к связанным объектам.
- `$peerEntity` — класс партнерской сущности.
- `configureTableName($name)` — имя промежуточной таблицы.
- `configureJoinType($type)` — тип соединения; по умолчанию LEFT.
- `getMediatorEntity()->createDbTable()` — создание промежуточной таблицы
  установщиком.

## Пример

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/booktable.php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\Relations\ManyToMany; // Импорт класса ManyToMany для создания связей «многие ко многим»

class BookTable extends \Bitrix\Main\ORM\Data\DataManager // Класс BookTable наследует DataManager для работы с данными
{
    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение связи «многие ко многим» с таблицей AuthorTable
            (new ManyToMany('AUTHORS', AuthorTable::class))
                ->configureTableName('my_book_author') // Указание имени таблицы-связки
        ];
    }
}
```

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/authortable.php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\Relations\ManyToMany; // Импорт класса ManyToMany для создания связей «многие ко многим»

class AuthorTable extends \Bitrix\Main\ORM\Data\DataManager // Класс AuthorTable наследует DataManager для работы с данными
{
    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение связи «многие ко многим» с таблицей BookTable
            (new ManyToMany('BOOKS', BookTable::class))
                ->configureTableName('my_book_author') // Указание имени таблицы-связки
        ];
    }
}
```

Промежуточная таблица для связи с целочисленными первичными ключами:

```sql
CREATE TABLE my_book_author (
    BOOK_ID INTEGER NOT NULL,
    AUTHOR_ID INTEGER NOT NULL,
    PRIMARY KEY (BOOK_ID, AUTHOR_ID)
);
```

Если в таблице книг есть записи с ID `1` и `2`, а в таблице авторов — с ID `17`
и `18`, добавьте связи для примеров выборки ниже:

```sql
INSERT INTO my_book_author (BOOK_ID, AUTHOR_ID) VALUES
    (1, 18),
    (2, 17),
    (2, 18);
```

Как и в случае с `Reference` и `OneToMany`, здесь можно переопределить тип
джойна с помощью метода `configureJoinType`. По умолчанию используется тип LEFT.

```php
use Bitrix\Main\ORM\Fields\Relations\ManyToMany;

(new ManyToMany('AUTHORS', AuthorTable::class))
    ->configureTableName('my_book_author') // Указание имени таблицы-связки
    ->configureJoinType('inner') // Указание типа соединения INNER JOIN
;
```

## Антипаттерны

### ❌ Задать `configureTableName()` и не создать таблицу
**Почему плохо:** метод только сообщает ORM имя; если таблицы нет, запросы
связи завершатся ошибкой SQL.
**Как надо:** создавать таблицу установщиком через
`getMediatorEntity()->createDbTable()` или отдельным `CREATE TABLE`.

### ❌ Использовать `ManyToMany` при наличии вспомогательных полей
**Почему плохо:** через `ManyToMany` нельзя прочитать или обновить `QUANTITY` и
другие поля промежуточной таблицы; `addTo*()` пишет только значения по
умолчанию.
**Как надо:** описывать отдельную сущность-посредник и связь `OneToMany`.

### ❌ Рассчитывать на автоматическое создание таблицы при вызове связи
**Почему плохо:** объект связи создаётся в памяти, но схема базы не меняется;
ошибка проявится только на реальном запросе.
**Как надо:** включать создание промежуточной таблицы в установщик модуля.

## Чек-лист

- [ ] Промежуточная таблица создана установщиком или отдельным `CREATE TABLE`?
- [ ] `configureTableName()` указывает на существующую таблицу?
- [ ] Связь объявлена в обеих сущностях с одним именем таблицы?
- [ ] Тип соединения осознанно оставлен LEFT или задан `inner`?
- [ ] В промежуточной таблице нет вспомогательных полей, которые нужно читать?

## Связанные разделы

- @docs/orm/entity-relations/many-to-many-mediator.md — устройство посредника.
- @docs/orm/entity-relations/many-to-many-data.md — работа со связью.
- @docs/orm/entity-relations/many-to-many-extra-data.md — связь с данными.
