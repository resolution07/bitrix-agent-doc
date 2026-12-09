---
title: "Связь N:1: поле Reference"
description: "Описание связи «многие к одному» в ORM: параметры конструктора Reference, условие Join::on, префиксы this. и ref., типы JOIN и configureJoinType."
ai_summary: "Reference связывает текущую сущность со связанной по условию Join::on с префиксами this. и ref.; третий аргумент обязателен и непуст. По умолчанию LEFT JOIN, тип меняется configureJoinType()."
tags: [bitrix, d7, orm, relations, reference, join]
---

# Связь N:1: поле Reference

## Описание

Каждая книга издается в одном издательстве, что создает отношение «N книг —
1 издательство». Для реализации этой связи необходимо добавить поле
`PUBLISHER_ID` в таблицу книг и создать связь между таблицами книг и издательств.

`PUBLISHER_ID` — это внешний ключ, связывающий таблицу книг с таблицей
издательств. Связь описывает класс `Reference` из пространства имен
`Bitrix\Main\ORM\Fields\Relations`. Условие соединения `Join::on` указывает, что
поле `PUBLISHER_ID` в таблице книг должно соответствовать полю `ID` в таблице
издательств.

## Границы

- Покрывает: `Reference($name, $referenceEntity, $referenceFilter)`, `Join::on` с префиксами `this.` и `ref.`, `configureJoinType()`.
- Не покрывает: чтение и установку связи и обратную сторону связи 1:N.
- Смежное — `@docs/orm/entity-relations/reference-read-write.md` — чтение и установка; `@docs/orm/entity-relations/one-to-many.md` — обратная сторона.

## Как выбрать

- Связанная запись обязательна — `inner`, остальные записи не нужны.
- Связанной записи может не быть — оставить LEFT JOIN по умолчанию.

## Параметры

- `$name` — имя поля.
- `$referenceEntity` — класс связываемой сущности.
- `$referenceFilter` — обязательное непустое условие соединения таблиц.
  Префиксы `this.` и `ref.` указывают на поля текущей и связанной сущностей.
  Дополнительные условия можно включить в этот же фильтр.
- Тип соединения задает `configureJoinType`. Доступны INNER JOIN, LEFT JOIN и
  RIGHT JOIN. По умолчанию используется LEFT JOIN.

## Пример

Сначала добавьте поле `PUBLISHER_ID` в класс `BookTable`:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\IntegerField;

class BookTable extends \Bitrix\Main\ORM\Data\DataManager
{
    public static function getMap()
    {
        return [
            new IntegerField('PUBLISHER_ID'), // Поле PUBLISHER_ID, целочисленное
        ];
    }
}
```

Затем определите связь «многие к одному»:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\Relations\Reference;
use Bitrix\Main\ORM\Query\Join;

class BookTable extends \Bitrix\Main\ORM\Data\DataManager
{
    public static function getMap()
    {
        return [
            new IntegerField('PUBLISHER_ID'), // Поле PUBLISHER_ID, целочисленное

            // Определение связи с таблицей PublisherTable
            (new Reference(
                'PUBLISHER', // Имя связи
                PublisherTable::class, // Класс связанной таблицы
                Join::on('this.PUBLISHER_ID', 'ref.ID') // Условие соединения: связывает PUBLISHER_ID с ID в PublisherTable
            ))
                ->configureJoinType('inner'), // Установка типа соединения: INNER JOIN
        ];
    }
}
```

## Антипаттерны

### ❌ Забыть поле внешнего ключа в `getMap()`
**Почему плохо:** условие `Join::on('this.PUBLISHER_ID', 'ref.ID')` ссылается
на поле, которого нет в карте; запрос завершится ошибкой `Unknown field`.
**Как надо:** объявлять `IntegerField('PUBLISHER_ID')` в той же карте, что и
связь.

### ❌ Использовать `INNER JOIN`, когда связанной записи может не быть
**Почему плохо:** при `configureJoinType('inner')` книги без издательства
исчезают из выборки, хотя сами записи существуют.
**Как надо:** оставлять LEFT JOIN по умолчанию, а `inner` включать только если
нужны исключительно записи со связью.

### ❌ Оставлять условие соединения пустым
**Почему плохо:** `$referenceFilter` — обязательное непустое условие; без него
связь не будет построена.
**Как надо:** всегда передавать `Join::on(...)` или эквивалентное условие с
префиксами `this.` и `ref.`.

## Чек-лист

- [ ] Поле внешнего ключа объявлено в `getMap()` вместе со связью?
- [ ] Условие `Join::on` непустое и использует префиксы `this.` и `ref.`?
- [ ] Тип соединения LEFT, если связанной записи может не быть?
- [ ] `Reference` объявлен в сущности, где хранится внешний ключ?
- [ ] Имя поля связи не конфликтует с именем скалярного поля?

## Связанные разделы

- @docs/orm/entity-relations/reference-read-write.md — чтение и установка связи.
- @docs/orm/entity-relations/one-to-many.md — обратная сторона связи.
- @docs/orm/querying-data/relations-and-decompose.md — выборки с отношениями.
