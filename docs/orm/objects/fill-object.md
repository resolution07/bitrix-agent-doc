---
title: "Дозагрузка объекта методом fill"
description: "fill() объекта ORM: дозагрузка одного поля fillTitle(), нескольких полей и по маскам FieldTypeMask; почему для набора объектов нужен fill коллекции."
ai_summary: "Чтобы дозаполнить объект с неполными данными, вызывают fillTitle() или универсальный fill(['NAME','LAST_NAME']). Маска FieldTypeMask выбирает группу полей; несколько объектов выгоднее заполнять через коллекцию."
tags: [bitrix, d7, orm, object, fill, fieldtypemask]
---

# Дозагрузка объекта методом fill

## Описание

Чтобы дозаполнить объект с неполными данными, нужно использовать именованный
метод `fill`. Например, если объект восстановлен через `wakeUp()` только с `ID` и
`NAME`, метод `fillLastName()` загрузит фамилию из базы. Метод корректно
дозаполняет объект, считая данные актуальными.

Кроме именованных методов, существует универсальный метод `fill`, который
предоставляет больше возможностей: он принимает список полей, может заполнить все
незаполненные поля или выбрать их по маске.

Если нужно дозаполнить несколько объектов, используйте метод для коллекции
объектов вместо выполнения операций в цикле. Это минимизирует количество запросов
к базе данных.

## Параметры

- `fillLastName()` — дозагружает одно поле.
- `fill(['NAME', 'LAST_NAME'])` — дозагружает перечисленные поля.
- `fill()` — заполняет все незаполненные поля.
- `fill(FieldTypeMask::SCALAR)` — заполняет поля по маске.

Маски бывают:

- `SCALAR` — скалярные поля `Bitrix\Main\ORM\Fields\ScalarField`;
- `EXPRESSION` — выражения `Bitrix\Main\ORM\Fields\ExpressionField`;
- `USERTYPE` — пользовательские поля;
- `REFERENCE` — отношения 1:1 и N:1 `ORM\Fields\Relations\Reference`;
- `ONE_TO_MANY` — отношения 1:N `ORM\Fields\Relations\OneToMany`;
- `MANY_TO_MANY` — отношения N:M `ORM\Fields\Relations\ManyToMany`;
- `FLAT` — скалярные поля и выражения;
- `RELATION` — все отношения;
- `ALL` — все доступные поля.

## Пример

```php
// Изначально у нас есть только ID и NAME
$author = \SomePartner\MyBooksCatalog\EO_Author::wakeUp(
    ['ID' => 17, 'NAME' => 'Name 17']
);
// Добавляем LAST_NAME из базы данных
$author->fillLastName();
```

```php
$author = \SomePartner\MyBooksCatalog\EO_Author::wakeUp(17);

// Заполнение нескольких полей
$author->fill(['NAME', 'LAST_NAME']);

// Заполнение всех незаполненных полей
$author->fill();

// Заполнение полей по маске, например, все незаполненные скалярные поля
$author->fill(\Bitrix\Main\ORM\Fields\FieldTypeMask::SCALAR);

// Незаполненные скалярные и пользовательские поля
$author->fill(
    \Bitrix\Main\ORM\Fields\FieldTypeMask::SCALAR
    | \Bitrix\Main\ORM\Fields\FieldTypeMask::USERTYPE
);
```

## Антипаттерны

### ❌ Дозаполнять объекты по одному в цикле
```php
// ПЛОХО
foreach ($authors as $author)
{
    $author->fillLastName();
}
```
**Почему плохо:** каждый вызов — отдельный запрос к базе; для набора объектов
получается N+1 запрос.
**Как надо:** вызвать `fill(['LAST_NAME'])` один раз у коллекции.

### ❌ Вызывать `fill()` без аргументов, когда нужно одно поле
**Почему плохо:** метод загрузит все незаполненные поля, включая отношения, —
это лишние данные и лишняя работа SQL.
**Как надо:** перечислять конкретные поля или брать узкую маску, например
`FieldTypeMask::SCALAR`.

## Связанные разделы

- @docs/orm/collections/collection-fill.md — `fill()` коллекции.
- @docs/orm/objects/object-field-checks.md — проверка заполненности.
- @docs/orm/objects/wakeup-object.md — восстановление объекта.
