---
title: "Связь N:M с дополнительными данными"
description: "Связь N:M с дополнительными данными: отдельная сущность StoreBook с QUANTITY, OneToMany вместо ManyToMany и выборка записей связи."
ai_summary: "Если в связи есть свои поля (QUANTITY), ManyToMany не подходит: создают сущность-посредник StoreBook с Reference на обоих партнёров и описывают связь через OneToMany. Выборка возвращает объекты связи, а не партнёров."
tags: [bitrix, d7, orm, relations, manytomany, onetomany, mediator]
---

# Связь N:M с дополнительными данными

## Описание

Когда есть дополнительные данные, отношение следует описывать отдельной
сущностью. Например, кроме первичных ключей исходных сущностей `STORE_ID` и
`BOOK_ID` есть еще количество книг `QUANTITY`. Эти данные принадлежат не книге и
не магазину, а самой связи, поэтому хранятся в промежуточной таблице.

Использование `ManyToMany` ограничено, потому что это поле не предоставляет
доступ к вспомогательным данным, таким как `QUANTITY`. С помощью `removeFrom*()`
можно удалить связь, а с помощью `addTo*()` — добавить связь со значением
`QUANTITY` только по умолчанию, без возможности обновить его.

Поэтому в случае со вспомогательными данными используйте вместо поля
`ManyToMany` тип `OneToMany`. Промежуточная сущность `StoreBookTable` содержит
оба первичных ключа, ссылки `Reference` на партнеров и поле `QUANTITY`. Со стороны
книги и магазина описывают по связи `OneToMany`. Выборка будет аналогична
отношениям 1:N, но вернутся объекты отношения `StoreBook`, а не сущности-партнера.

## Границы

- Покрывает: сущность-посредник `StoreBookTable` с полями `STORE_ID`, `BOOK_ID`, `QUANTITY`, ссылками `Reference` и связями `OneToMany`.
- Не покрывает: CRUD записей связи и базовое поле `ManyToMany` без вспомогательных данных.
- Смежное — `@docs/orm/entity-relations/many-to-many-extra-data-crud.md` — CRUD записей связи; `@docs/orm/entity-relations/one-to-many.md` — связь `OneToMany`.

## Как выбрать

- В связи есть собственные поля вроде `QUANTITY` — отдельная сущность и `OneToMany`.
- Вспомогательных полей нет — достаточно `ManyToMany`.

## Параметры

- `STORE_ID`, `BOOK_ID` — первичные ключи из таблиц `StoreTable` и `BookTable`.
- `QUANTITY` — дополнительное поле, значение по умолчанию `0`.
- `OneToMany('STORE_ITEMS', StoreBookTable::class, 'BOOK')` — связь со стороны
  книги.
- `OneToMany('BOOK_ITEMS', StoreBookTable::class, 'STORE')` — связь со стороны
  магазина.

## Пример

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\Relations\Reference; // Импорт класса Reference для создания ссылок на другие таблицы
use Bitrix\Main\ORM\Query\Join; // Импорт класса Join для определения условий соединения

// Класс StoreBookTable наследует DataManager для работы с данными
class StoreBookTable extends DataManager
{
    // Метод для получения имени таблицы
    public static function getTableName()
    {
        return 'my_store_book'; // Имя таблицы, которая хранит данные о книгах в магазинах
    }

    // Метод для определения карты полей таблицы
    public static function getMap()
    {
        return [
            // Определение поля STORE_ID как первичного ключа
            (new IntegerField('STORE_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу StoreTable
            (new Reference('STORE', StoreTable::class,
                Join::on('this.STORE_ID', 'ref.ID')))
                ->configureJoinType('inner'),

            // Определение поля BOOK_ID как первичного ключа
            (new IntegerField('BOOK_ID'))
                ->configurePrimary(true),

            // Определение ссылки на таблицу BookTable
            (new Reference('BOOK', BookTable::class,
                Join::on('this.BOOK_ID', 'ref.ID')))
                ->configureJoinType('inner'),

            // Определение поля QUANTITY для хранения количества Книг
            (new IntegerField('QUANTITY'))
                ->configureDefaultValue(0) // Установка значения по умолчанию
        ];
    }
}
```

В случае со вспомогательными данными используйте вместо поля `ManyToMany` тип
`OneToMany`:

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/booktable.php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\Relations\OneToMany; // Импорт класса OneToMany для создания связи «один ко многим»

// Класс BookTable наследует DataManager для работы с данными
class BookTable extends \Bitrix\Main\ORM\Data\DataManager
{
    public static function getMap() // Метод определяет карту полей таблицы
    {
        return [
            // Здесь могут быть другие поля и связи, определенные для таблицы книг

            // Определение связи «один ко многим» с таблицей StoreBookTable
            (new OneToMany('STORE_ITEMS', StoreBookTable::class, 'BOOK'))
            // 'STORE_ITEMS' — имя связи, используемое для доступа к связанным записям
            // StoreBookTable::class — класс таблицы, с которой устанавливается связь
            // 'BOOK' — поле в StoreBookTable, используемое для связи с таблицей книг
        ];
    }
}
```

Со стороны магазина опишите связь так же:

```php
// Файл /local/modules/somepartner.mybookscatalog/lib/storetable.php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\Relations\OneToMany; // Импорт класса OneToMany для создания связи «один ко многим»

// Класс StoreTable наследует DataManager для работы с данными
class StoreTable extends \Bitrix\Main\ORM\Data\DataManager
{
    public static function getMap() // Метод определяет карты полей таблицы
    {
        return [
            // Здесь могут быть другие поля и связи, определенные для таблицы магазинов

            // Определение связи «один ко многим» с таблицей StoreBookTable
            (new OneToMany('BOOK_ITEMS', StoreBookTable::class, 'STORE'))
            // 'BOOK_ITEMS' — имя связи, используемое для доступа к связанным записям
            // StoreBookTable::class — класс таблицы, с которой устанавливается связь
            // 'STORE' — поле в StoreBookTable, используемое для связи с таблицей магазинов
        ];
    }
}
```

Выборка будет аналогична отношениям 1:N, но на этот раз будут возвращаться
объекты отношения `StoreBook`, а не сущности-партнера.

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1, [
    'select' => ['*', 'STORE_ITEMS'] // Выбираем все поля книги и связанные записи о наличии в магазинах
])->fetchObject();

foreach ($book->getStoreItems() as $storeItem) // Перебираем все связанные записи о наличии книги в магазинах
{
    printf(
        'store "%s" has %s of book "%s"', // Форматируем строку для вывода информации
        $storeItem->getStoreId(), // Получаем ID магазина
        $storeItem->getQuantity(), // Получаем количество книг в магазине
        $storeItem->getBookId() // Получаем ID книги
    );
    // Пример вывода: store "33" has 4 of book "1"
}
```

## Антипаттерны

### ❌ Использовать `ManyToMany` и пытаться читать `QUANTITY`
**Почему плохо:** поле связи не даёт доступа к вспомогательным колонкам:
прочитать количество нельзя, а `addTo*()` записывает только значение по
умолчанию.
**Как надо:** описывать отдельную сущность-посредник и связь `OneToMany`.

### ❌ Описывать `OneToMany` без `Reference` в посреднике
**Почему плохо:** третий аргумент `OneToMany` — имя поля `Reference` в связанной
сущности; без него связь не построится.
**Как надо:** объявлять в `StoreBookTable` ссылки `STORE` и `BOOK` и ссылаться
на них в `OneToMany`.

### ❌ Хранить количество в таблице книг или магазинов
**Почему плохо:** количество зависит от пары «магазин — книга»; в основной
таблице его нельзя корректно хранить для нескольких магазинов.
**Как надо:** держать `QUANTITY` в промежуточной сущности связи.

## Чек-лист

- [ ] `QUANTITY` хранится в промежуточной сущности, а не в таблице книг или магазинов?
- [ ] У посредника объявлены `Reference` `STORE` и `BOOK`?
- [ ] Третий аргумент `OneToMany` совпадает с именем поля `Reference`?
- [ ] Оба поля `STORE_ID` и `BOOK_ID` помечены `configurePrimary(true)`?
- [ ] Выборка возвращает объекты `StoreBook`, а не сущности-партнеры?

## Связанные разделы

- @docs/orm/entity-relations/many-to-many-extra-data-crud.md — CRUD записей
  связи.
- @docs/orm/entity-relations/many-to-many.md — ограничения `ManyToMany`.
- @docs/orm/entity-relations/one-to-many.md — связь `OneToMany`.
