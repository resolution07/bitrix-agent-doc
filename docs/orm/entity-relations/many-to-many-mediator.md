---
title: "Промежуточная сущность ManyToMany"
description: "Устройство промежуточной сущности ManyToMany: автоматическая карта полей, имена BOOK_ID/AUTHOR_ID и явная настройка через configure*-методы."
ai_summary: "Для связи N:M ORM создаёт скрытую сущность с двумя первичными ключами и Reference на партнёров. Имена полей образуются из имён сущностей; их переопределяют configureLocalPrimary, configureRemotePrimary и методы Reference."
tags: [bitrix, d7, orm, relations, manytomany, mediator, configure]
---

# Промежуточная сущность ManyToMany

## Описание

В памяти автоматически создается временная сущность для работы с промежуточной
таблицей. Это типовая сущность с направленными отношениями 1:N к исходным
сущностям-партнерам: `BOOK_ID` и `AUTHOR_ID` — первичные ключи из таблиц
`BookTable` и `AuthorTable`, а `Reference` — ссылки на исходные таблицы.

Имена полей формируются на основе имен сущностей и их первичных ключей:
`BOOK_ID` — snake_case от `Book` плюс primary-поле `ID`, `BOOK` — snake_case от
`Book`, и аналогично для автора.

Если необходимо явно задать имена полей или работать со сложными первичными
ключами, используйте конфигурирующие методы. `configureLocalPrimary` указывает,
как будет называться привязка к полю из первичного ключа текущей сущности.
`configureRemotePrimary` задает соответствие полей первичного ключа
сущности-партнера. `configureLocalReference` и `configureRemoteReference` задают
имена референсов к исходным сущностям. Имена должны быть согласованы с обеих
сторон связи.

## Границы

- Покрывает: скрытую промежуточную сущность `ManyToMany` — имена `BOOK_ID`, `AUTHOR_ID` и методы `configureLocalPrimary`, `configureRemotePrimary`, `configureLocalReference`, `configureRemoteReference`.
- Не покрывает: создание промежуточной таблицы и операции добавления и выборки связи.
- Смежное — `@docs/orm/entity-relations/many-to-many.md` — базовая связь N:M; `@docs/orm/entity-relations/many-to-many-data.md` — операции со связью.

## Как выбрать

- Имена колонок по умолчанию подходят — дополнительные настройки не нужны.
- Нужны свои имена или сложные первичные ключи — методы `configure*` с обеих сторон.

## Параметры

- `configureLocalPrimary($field, $column)` — локальный ключ и его колонка в
  таблице-связке.
- `configureRemotePrimary($field, $column)` — ключ партнера и его колонка.
- `configureLocalReference($name)` — имя локального референса.
- `configureRemoteReference($name)` — имя референса партнера.

## Пример

```php
class ... extends \Bitrix\Main\ORM\Data\DataManager
{
    // Метод для получения имени таблицы
    public static function getTableName()
    {
        return 'my_book_author'; // Имя таблицы-связки
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля BOOK_ID как первичного ключа
            (new IntegerField('BOOK_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу BookTable
            (new Reference('BOOK', BookTable::class,
                Join::on('this.BOOK_ID', 'ref.ID')))
                ->configureJoinType('inner'),

            // Определение поля AUTHOR_ID как первичного ключа
            (new IntegerField('AUTHOR_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу AuthorTable
            (new Reference('AUTHOR', AuthorTable::class,
                Join::on('this.AUTHOR_ID', 'ref.ID')))
                ->configureJoinType('inner'),
        ];
    }
}
```

Имена полей формируются на основе имен сущностей и их первичных ключей.

```php
new IntegerField('BOOK_ID') - snake_case от Book + primary поле ID
new Reference('BOOK') - snake_case от Book
new IntegerField('AUTHOR_ID') - snake_case от Author + primary поле ID
new Reference('AUTHOR') - snake_case от Author
```

Описание связи «книга — автор» с явными именами:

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
            // Определение связи "многие ко многим" с таблицей AuthorTable
            (new ManyToMany('AUTHORS', AuthorTable::class))
                ->configureTableName('my_book_author') // Указание имени таблицы-связки
                ->configureLocalPrimary('ID', 'MY_BOOK_ID') // Указание локального первичного ключа и его соответствия в таблице-связке
                ->configureLocalReference('MY_BOOK') // Указание локальной ссылки
                ->configureRemotePrimary('ID', 'MY_AUTHOR_ID') // Указание удаленного первичного ключа и его соответствия в таблице-связке
                ->configureRemoteReference('MY_AUTHOR') // Указание удаленной ссылки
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
                ->configureLocalPrimary('ID', 'MY_AUTHOR_ID') // Указание локального первичного ключа и его соответствия в таблице-связке
                ->configureLocalReference('MY_AUTHOR') // Указание локальной ссылки
                ->configureRemotePrimary('ID', 'MY_BOOK_ID') // Указание удаленного первичного ключа и его соответствия в таблице-связке
                ->configureRemoteReference('MY_BOOK') // Указание удаленной ссылки
        ];
    }
}
```

Системная сущность отношений:

```php
class ... extends \Bitrix\Main\ORM\Data\DataManager
{
    // Метод для получения имени таблицы
    public static function getTableName()
    {
        return 'my_book_author'; // Имя таблицы-связки
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля MY_BOOK_ID как первичного ключа
            (new IntegerField('MY_BOOK_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу BookTable
            (new Reference('MY_BOOK', BookTable::class,
                Join::on('this.MY_BOOK_ID', 'ref.ID')))
                ->configureJoinType('inner'),

            // Определение поля MY_AUTHOR_ID как первичного ключа
            (new IntegerField('MY_AUTHOR_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу AuthorTable
            (new Reference('MY_AUTHOR', AuthorTable::class,
                Join::on('this.MY_AUTHOR_ID', 'ref.ID')))
                ->configureJoinType('inner'),
        ];
    }
}
```

## Антипаттерны

### ❌ Переопределять имена только с одной стороны связи
**Почему плохо:** вторая сторона продолжает искать колонки `BOOK_ID` и
`AUTHOR_ID`, которых в таблице-связке уже нет.
**Как надо:** согласованно задавать `configureLocalPrimary` и
`configureRemotePrimary` в обеих сущностях и создавать колонки с этими именами.

### ❌ Ожидать, что `configureLocalPrimary()` изменит таблицу
**Почему плохо:** методы только описывают карту в памяти; схема промежуточной
таблицы остается прежней.
**Как надо:** приводить SQL-таблицу в соответствие с заданными именами колонок.

## Чек-лист

- [ ] `configureLocalPrimary()` и `configureRemotePrimary()` заданы согласованно в обеих сущностях?
- [ ] Колонки таблицы-связки названы так же, как в `configure*`-методах?
- [ ] Учтено, что `configure*` меняет только карту в памяти, а не схему таблицы?
- [ ] Имена полей собраны из имени сущности и первичного ключа по snake_case?
- [ ] В промежуточной карте есть `Reference` с условием `Join::on` для обеих сторон?

## Связанные разделы

- @docs/orm/entity-relations/many-to-many.md — базовая связь N:M.
- @docs/orm/entity-relations/many-to-many-data.md — операции со связью.
- @docs/orm/entity-relations/many-to-many-extra-data.md — связь с полями.
