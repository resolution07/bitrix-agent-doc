---
title: "Класс сущности и метод getMap"
description: "Описание сущности на PHP: класс-наследник DataManager, имя таблицы в getTableName, поля в getMap, скалярные поля и настройка через configure*."
ai_summary: "Сущность описывается классом с окончанием Table, наследником DataManager. getTableName задает имя таблицы, getMap возвращает массив полей. Скалярное поле — наследник ScalarField, настройки задаются цепочкой configure*."
tags: [bitrix, d7, orm, datamanager, getmap, entity]
---

# Класс сущности и метод getMap

## Описание

Для описания сущностей используется PHP. Это обеспечивает гибкость и позволяет
использовать возможности языка для настройки сущностей.

Класс сущности наследует `Bitrix\Main\ORM\Data\DataManager` и описывает таблицу:
ее имя и набор полей. Поля создаются объектами классов из
`Bitrix\Main\ORM\Fields`, а метод `getMap()` собирает их в массив.

## Границы

- Покрывает: класс-наследник `DataManager`, окончание `Table`, `getTableName()`, `getMap()`, скалярные поля и цепочки `configure*`.
- Не покрывает: создание таблицы по описанию и объектную модель записи.
- Смежное: сами сущности и связи — `@docs/orm/orm-concepts/orm-and-entities.md`; создание таблицы по map — `@docs/orm/annotations/generated-entity-classes.md`.

## Параметры

-  Класс `BookTable` описывает сущность «Книга».

   Имя класса сущности должно заканчиваться на `Table`, например `BookTable`:
   ORM получает имя сущности, отрезая от имени класса последние пять символов.
   Имя без окончания, `Book`, занимает класс объекта записи — о нем читайте в
   статье «Объекты».

-  Имя таблицы можно задать в методе `getTableName`, например, `my_book`. Если
   метод не определен, имя таблицы формируется автоматически из неймспейса и
   названия класса, например, `b_somepartner_mybookscatalog_book`.

-  Скалярное поле — объект класса-наследника
   `Bitrix\Main\ORM\Fields\ScalarField`, оно соответствует колонке таблицы.
   Например, `IntegerField` — для целых чисел, `StringField` — для строк,
   `DateField` — для дат. Вычисляемые поля `ExpressionField` и поля связей
   наследуют другие классы.

-  Метод `getMap()` описывает структуру сущности и возвращает массив полей.

## Пример

Пример определения типов данных:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\DateField;
use Bitrix\Main\ORM\Fields\IntegerField;
use Bitrix\Main\ORM\Fields\StringField;

class BookTable extends DataManager
{
    public static function getTableName(): string
    {
        return 'my_book';
    }

    public static function getMap(): array
    {
        return [
            new IntegerField('ID'),
            new StringField('ISBN'),
            new StringField('TITLE'),
            new DateField('PUBLISH_DATE'),
        ];
    }
}
```

**Пример.** Поле `ID` настроено цепочкой как первичный ключ с автоинкрементом.

```php
use Bitrix\Main\ORM\Fields\IntegerField;

(new IntegerField('ID'))
    ->configurePrimary()
    ->configureAutocomplete()
;
```

## Антипаттерны

### ❌ Создание колонок вручную в обход `getMap()`
**Почему плохо:** ORM не узнает о поле, не применит к нему валидаторы и не
включит его в выборку; схема в базе и описание сущности расходятся.
**Как надо:** добавлять поле объектом `*Field` в массив `getMap()` и создавать
таблицу через `createDbTable()`.

## Чек-лист

- [ ] Класс сущности наследует `DataManager` и заканчивается на `Table`?
- [ ] Имя таблицы задано в `getTableName()` или осознанно оставлено автоматическим?
- [ ] Каждое поле создано объектом класса из `Bitrix\Main\ORM\Fields`?
- [ ] Первичный ключ настроен через `configurePrimary()` и `configureAutocomplete()`?
- [ ] Колонки не создаются вручную в обход `getMap()`?
- [ ] Таблица создана через `createDbTable()` по описанию сущности?

## Связанные разделы
- @docs/orm/orm-concepts/orm-and-entities.md — ORM и сущности.
- @docs/orm/entity-relations/overview.md — связи между сущностями.
- @docs/orm/querying-data/getlist-basics.md — выборка через `getList()`.
