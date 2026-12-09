---
title: "collectValues() объекта: значения в массив"
description: "collectValues() объекта ORM: все значения в массив, режимы Values::ACTUAL/CURRENT/ALL, маска FieldTypeMask и исключение типов побитовым И."
ai_summary: "collectValues() возвращает значения объекта массивом. Первый аргумент Values выбирает актуальные, текущие или оба набора, второй FieldTypeMask ограничивает типы полей, а маску можно комбинировать и исключать через побитовые операции."
tags: [bitrix, d7, orm, object, collectvalues, fieldtypemask]
---

# collectValues() объекта: значения в массив

## Описание

Метод `collectValues` возвращает все значения объекта в виде массива. Это
удобно, когда объект нужно превратить в снимок данных: для логирования, экспорта,
сравнения или передачи во внешний код, который не умеет работать с ORM.

Можно использовать фильтры для уточнения набора полей и типа данных. Первый
аргумент — режим значений: `Values::ACTUAL` (загруженные из базы),
`Values::CURRENT` (изменённые в сеансе) или `Values::ALL` (оба набора).
Вторым аргументом передается маска, определяющая типы полей.

Маски можно комбинировать побитовым ИЛИ, а ненужные типы исключать через
`& ~`. Например, чтобы получить все типы, кроме пользовательских, маску `ALL`
объединяют с отрицанием `USERTYPE`.

## Границы

- Покрывает: `collectValues()`, режимы `Values::ACTUAL`, `Values::CURRENT`, `Values::ALL` и маску `FieldTypeMask` с побитовыми операциями.
- Не покрывает: чтение отдельных полей и `collectValues()` коллекции.
- Смежное — `@docs/orm/objects/read-object-values.md` — чтение отдельных полей; `@docs/orm/collections/collection-collect-values.md` — `collectValues()` коллекции.

## Как выбрать

- Нужны значения из базы — `Values::ACTUAL`.
- Нужны несохраненные изменения — `Values::CURRENT`.
- Нужны оба набора — `Values::ALL`.

## Параметры

- `collectValues()` — все загруженные и текущие значения.
- `$valuesType` — `Values::ACTUAL`, `Values::CURRENT` или `Values::ALL`.
- `$fieldsMask` — маска `FieldTypeMask`: `SCALAR`, `USERTYPE`, `ALL` и другие.
- Побитовые операции позволяют комбинировать и исключать маски.

## Пример

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
$values = $book->collectValues();
```

```php
$values = $book->collectValues(\Bitrix\Main\ORM\Objectify\Values::ACTUAL);
$values = $book->collectValues(\Bitrix\Main\ORM\Objectify\Values::CURRENT);
$values = $book->collectValues(\Bitrix\Main\ORM\Objectify\Values::ALL);
```

```php
$values = $book->collectValues(
    \Bitrix\Main\ORM\Objectify\Values::CURRENT,
    \Bitrix\Main\ORM\Fields\FieldTypeMask::SCALAR
);
$values = $book->collectValues(
    \Bitrix\Main\ORM\Objectify\Values::ALL,
    \Bitrix\Main\ORM\Fields\FieldTypeMask::ALL & ~\Bitrix\Main\ORM\Fields\FieldTypeMask::USERTYPE
);
```

## Антипаттерны

### ❌ Путать `Values::ACTUAL` и `Values::CURRENT`
```php
// ПЛОХО
$book->setTitle('New title');
$values = $book->collectValues(\Bitrix\Main\ORM\Objectify\Values::ACTUAL);
// в массиве старое значение
```
**Почему плохо:** `ACTUAL` — это данные из базы, а не изменения текущего сеанса;
для проверки несохранённых значений нужен `CURRENT`.
**Как надо:** выбирать `Values::CURRENT` для изменений и `Values::ALL`, когда
нужны оба набора.

### ❌ Ждать от метода только скалярные поля
**Почему плохо:** без маски в результат попадают значения разных типов, включая
пользовательские поля и отношения, поэтому структура массива глубже, чем
ожидается.
**Как надо:** передавать `FieldTypeMask::SCALAR` для плоского набора и
исключать ненужные типы через `& ~`.

## Чек-лист

- [ ] Режим `Values` соответствует задаче: `ACTUAL`, `CURRENT` или `ALL`?
- [ ] Маска `FieldTypeMask` задана, если нужен плоский набор?
- [ ] Исключение типов сделано через `& ~`, а не перечислением?
- [ ] Для несохраненных изменений используется `CURRENT`, а не `ACTUAL`?
- [ ] Результат не считается состоящим только из скалярных полей без маски?

## Связанные разделы

- @docs/orm/objects/read-object-values.md — чтение отдельных полей.
- @docs/orm/collections/collection-collect-values.md — `collectValues()`
  коллекции.
- @docs/orm/objects/object-field-checks.md — проверка заполненности полей.
