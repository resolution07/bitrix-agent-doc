---
title: "ORM D7: форматирование значений и SqlExpression"
description: "Хранение массивов через ArrayField и configureSerializationJson, модификаторы сохранения и чтения, обновление значения SQL-выражением через SqlExpression с плейсхолдерами."
ai_summary: "ArrayField с configureSerializationJson сохраняет массив как JSON; addSaveDataModifier и addFetchDataModifier задают свой формат. SqlExpression('?# + ?i', 'FIELD', $n) меняет значение в БД без предварительной выборки; переменные только через плейсхолдеры."
tags: [bitrix, d7, orm, arrayfield, sqlexpression, security]
---

# ORM D7: форматирование значений и SqlExpression

## Описание

Данные можно хранить в одном формате, а возвращать из ORM в другом. Для массивов
используйте `ArrayField`: он подключает модификаторы сохранения и чтения.
Метод `configureSerializationJson()` сохраняет массив в базе как JSON-строку.

Если нужен собственный формат, добавьте модификаторы поля:
`addSaveDataModifier()` добавляет модификатор сохранения (callback получает
значение перед записью в базу), `addFetchDataModifier()` — модификатор чтения
(callback получает значение после выборки).

`Bitrix\Main\DB\SqlExpression` задает значение поля через SQL-выражение. Он нужен,
когда новое значение зависит от текущего значения в базе: например, чтобы
увеличить `READERS_COUNT` на 1, передайте в `update` выражение `?# + 1` — база
изменит значение без отдельной выборки записи. Плейсхолдеры экранируют значения и
идентификаторы: `?#` — имя поля, `?i` — целое число. Список плейсхолдеров — в
статье «SqlExpression и SqlHelper».

## Границы

- Покрывает: `ArrayField` с `configureSerializationJson`, `addSaveDataModifier()`, `addFetchDataModifier()` и `SqlExpression` с плейсхолдерами.
- Не покрывает: полный список плейсхолдеров `SqlHelper`, риски SQL-инъекций.
- Смежное — `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md`, `@docs/security/sql-injection.md`.

## Как выбрать

- Если массив хранится как JSON — `configureSerializationJson()`.
- Если нужен собственный формат — пара модификаторов сохранения и чтения.
- Если значение зависит от текущего в базе — `SqlExpression`.

## Пример

```php
use Bitrix\Main\ORM\Fields\ArrayField;

(new ArrayField('EDITIONS_ISBN'))
    ->configureSerializationJson()
;
```

```php
use Bitrix\Main\ORM\Fields\TextField;

(new TextField('EDITIONS_ISBN'))
    ->addSaveDataModifier(static function (array $value): string
    {
        // Перед сохранением массив ISBN превращаем в строку
        return implode(',', $value);
    })
    ->addFetchDataModifier(static function (?string $value): array
    {
        if ($value === null || $value === '')
        {
            return [];
        }

        return explode(',', $value);
    })
;
```

```php
use Bitrix\Main\DB\SqlExpression;

BookTable::update($id, [
    'READERS_COUNT' => new SqlExpression('?# + 1', 'READERS_COUNT'),
]);
```

```php
use Bitrix\Main\DB\SqlExpression;

BookTable::update($id, [
    // ?# экранирует имя поля, ?i приводит значение к целому числу.
    'READERS_COUNT' => new SqlExpression('?# + ?i', 'READERS_COUNT', $readersCount),
]);
```

## Антипаттерны

### ❌ Конкатенация переменных в SQL-строке SqlExpression
**Почему плохо:** если значение добавить в SQL-строку напрямую через `.`, ORM не
приведет его к нужному типу и не экранирует. Это может привести к SQL-инъекции:
часть значения будет воспринята базой как SQL-команда.
**Как надо:** передавать переменные только через плейсхолдеры `SqlExpression`.

## Чек-лист

- [ ] Переменные передаются в `SqlExpression` только через плейсхолдеры?
- [ ] Для массива выбран `ArrayField` с нужной сериализацией?
- [ ] Модификаторы чтения и сохранения заданы парой?
- [ ] В SQL-строку не конкатенируются значения через `.`?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — плейсхолдеры и `SqlHelper`.
- @docs/security/sql-injection.md — риски SQL-инъекций.
