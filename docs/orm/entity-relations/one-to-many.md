---
title: "Связь 1:N: поле OneToMany"
description: "Описание связи «один ко многим» в ORM: параметры OneToMany, парное поле Reference, выборка коллекции связанных объектов и дублирование в массивах."
ai_summary: "OneToMany($name, $referenceEntity, $referenceName) описывает обратную сторону связи 1:N и ссылается на поле Reference связанной сущности. В объекте связь даёт коллекцию, в массиве — дублирование строк."
tags: [bitrix, d7, orm, relations, onetomany, collection]
---

# Связь 1:N: поле OneToMany

## Описание

Для двунаправленной связи «один ко многим» рассмотрим взаимодействие между двумя
таблицами: издательство `Publisher` и книги `Book`. Каждое издательство может
иметь множество книг, что соответствует типу связи `OneToMany`.

`OneToMany` описывает обратную сторону связи и ссылается на поле `Reference` в
связанной сущности. В объектной модели все связанные данные автоматически
объединяются в одну коллекцию: если у издательства есть две книги, результат
будет представлен в виде одного объекта, содержащего коллекцию этих книг.

Если запросить данные в виде массива, результат будет содержать дублирование
данных об издательстве для каждой связанной книги. Это важно учитывать при
подсчетах и пагинации: строк в результате столько, сколько связей, а не сколько
издательств.

## Границы

- Покрывает: `OneToMany($name, $referenceEntity, $referenceName)`, парное поле `Reference`, выборку коллекции и дублирование строк в массивах.
- Не покрывает: добавление и удаление связей и общие приемы выборки с отношениями.
- Смежное — `@docs/orm/entity-relations/one-to-many-manage.md` — управление связью; `@docs/orm/entity-relations/reference-relation.md` — сторона `Reference`.

## Как выбрать

- Нужен один объект с коллекцией связанных записей — `fetchObject()` и `getBooks()`.
- Нужны плоские массивы — помнить о дублировании строк и считать уникальные значения.

## Параметры

- `$name` — имя поля.
- `$referenceEntity` — класс связываемой сущности.
- `$referenceName` — имя поля `Reference` в связанной сущности.
- `configureJoinType` — тип соединения; по умолчанию LEFT JOIN.

## Пример

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager; // Импорт класса DataManager для работы с данными
use Bitrix\Main\ORM\Fields\Relations\OneToMany; // Импорт класса OneToMany для создания связей «один ко многим»

class PublisherTable extends DataManager // Класс PublisherTable наследует DataManager для работы с данными
{
    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение связи «один ко многим» с таблицей BookTable
            (new OneToMany('BOOKS', BookTable::class, 'PUBLISHER'))
                ->configureJoinType('inner') // Установка типа соединения: INNER JOIN
        ];
    }
}
```

Выберите данные через связь. Цикл `foreach` проходит по всем книгам, связанным с
текущим издательством, и выводит их названия.

```php
$publisher = \SomePartner\MyBooksCatalog\PublisherTable::getByPrimary(253, [
    'select' => ['*', 'BOOKS'] // Выбор всех полей издательства и связанных данных книг
])->fetchObject();

// Перебор всех книг, связанных с издательством
foreach ($publisher->getBooks() as $book)
{
    echo $book->getTitle(); // Вывод названия каждой книги
}
// Цикл выведет "Title 1" и "Title 2"
```

Если запросить данные в виде массива, результат будет содержать дублирование
данных об издательстве для каждой связанной книги.

```php
$data = \SomePartner\MyBooksCatalog\PublisherTable::getByPrimary(253, [
    'select' => ['*', 'BOOK_' => 'BOOKS'] // Выбор всех полей издательства и связанных данных книг с префиксом
])->fetchAll();

/* Вернет:
Array (
    [0] => Array (
        [ID] => 253
        [TITLE] => Publisher Title 253
        [BOOK_ID] => 1
        [BOOK_ISBN] => 9780321127426
        [BOOK_TITLE] => Title 1
        [BOOK_PUBLISH_DATE] => Bitrix\Main\Type\Date Object (...)
        [BOOK_PUBLISHER_ID] => 253
        [BOOK_IS_ARCHIVED] => Y
        [BOOK_EDITIONS_ISBN] => Array ()
        [BOOK_READERS_COUNT] => 0
    )
    [1] => Array (
        [ID] => 253
        [TITLE] => Publisher Title 253
        [BOOK_ID] => 2
        [BOOK_ISBN] => 9780134757599
        [BOOK_TITLE] => Title 2
        [BOOK_PUBLISH_DATE] => Bitrix\Main\Type\Date Object (...)
        [BOOK_PUBLISHER_ID] => 253
        [BOOK_IS_ARCHIVED] => N
        [BOOK_EDITIONS_ISBN] => Array ()
        [BOOK_READERS_COUNT] => 0
    )
)
*/
```

## Антипаттерны

### ❌ Описать `OneToMany` без парного `Reference`
**Почему плохо:** `OneToMany` ссылается на имя поля `Reference` в связанной
сущности; если такого поля нет, связь не будет построена.
**Как надо:** добавить в `BookTable` поле `PUBLISHER` типа `Reference` и только
после этого описывать `OneToMany` в `PublisherTable`.

### ❌ Ждать в `fetchAll()` одну строку на издательство
**Почему плохо:** результат содержит по строке на каждую связанную книгу, и
данные издательства дублируются — подсчеты и пагинация по строкам неверны.
**Как надо:** выбирать `fetchObject()` и обходить `getBooks()` либо считать
уникальные значения.

### ❌ Включать `INNER JOIN`, когда книг может не быть
**Почему плохо:** издательства без книг исчезнут из результата, хотя сами
записи существуют.
**Как надо:** оставлять LEFT JOIN по умолчанию и включать `inner` только
осознанно.

## Чек-лист

- [ ] В связанной сущности объявлено поле `Reference`, на которое ссылается `OneToMany`?
- [ ] Третий аргумент `OneToMany` совпадает с именем этого поля `Reference`?
- [ ] `fetchObject()` используется, когда нужен один объект с коллекцией?
- [ ] Дублирование строк учтено при подсчетах и пагинации в `fetchAll()`?
- [ ] `inner` join включен осознанно, когда записи без связи не нужны?

## Связанные разделы

- @docs/orm/entity-relations/one-to-many-manage.md — добавление и удаление связей.
- @docs/orm/entity-relations/reference-relation.md — сторона `Reference`.
- @docs/orm/querying-data/relations-and-decompose.md — LIMIT и декартово
  произведение.
