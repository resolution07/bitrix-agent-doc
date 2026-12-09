---
title: "collectValues() коллекции: значения в массив"
description: "collectValues() коллекции ORM: массив значений объектов, режимы Values::ACTUAL/CURRENT/ALL, маска FieldTypeMask и рекурсивный обход связей."
ai_summary: "collectValues($valuesType, $fieldsMask, $recursive) возвращает данные объектов массивом с ключом из первичного ключа в JSON. Values выбирает актуальные или текущие значения, FieldTypeMask ограничивает типы полей, recursive добавляет связи."
tags: [bitrix, d7, orm, collection, collectvalues, values]
---

# collectValues() коллекции: значения в массив

## Описание

Метод `collectValues` возвращает данные объектов в виде массива. ORM формирует
ключ массива из первичного ключа объекта, сериализуя его в JSON. Для составного
первичного ключа результатом будет JSON-строка, а для нового объекта без
первичного ключа ORM использует хеш объекта.

Аргументы метода позволяют выбрать, какие данные попадут в результат: тип
значений, типы полей и учёт связанных объектов. Это удобно для экспорта,
логирования и сравнения снимков данных.

## Границы

- Покрывает: `collectValues()` с режимами `Values::ACTUAL`, `CURRENT`, `ALL`, маску `FieldTypeMask` и рекурсивный обход связей.
- Не покрывает: методы `get*List()` и `get*Collection()`, состояния одного объекта.
- Смежное — `@docs/orm/objects/object-states.md`, `@docs/orm/objects/object-collect-values.md`.

## Как выбрать

- Если нужны значения из базы — `Values::ACTUAL`.
- Если нужны несохранённые изменения — `Values::CURRENT`.
- Если нужны оба набора — `Values::ALL`.

## Параметры

- `$valuesType` выбирает набор значений: `Values::ACTUAL` — фактические
  загруженные значения, `Values::CURRENT` — текущие изменённые значения,
  `Values::ALL` — оба набора.
- `$fieldsMask` ограничивает типы полей через маску `FieldTypeMask`. Например,
  `FieldTypeMask::SCALAR` оставляет в результате только скалярные поля, а
  `FieldTypeMask::ALL` возвращает все доступные типы полей.
- `$recursive` включает в результат значения связанных объектов и коллекций.
  Если передать `false`, метод вернет только значения текущих объектов
  коллекции.

Варианты вызова:

- `collectValues()` вернет все загруженные и текущие значения полей текущих
  объектов.
- `collectValues(Values::ALL, FieldTypeMask::SCALAR)` вернет только скалярные
  поля.
- `collectValues(Values::CURRENT, FieldTypeMask::SCALAR)` вернет только текущие
  значения скалярных полей.
- `collectValues(Values::ALL, FieldTypeMask::ALL, true)` добавит значения
  загруженных связанных объектов и коллекций.

## Пример

```php
use Bitrix\Main\ORM\Fields\FieldTypeMask;
use Bitrix\Main\ORM\Objectify\Values;
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$allValues = $books->collectValues();
$scalarValues = $books->collectValues(Values::ALL, FieldTypeMask::SCALAR);
$changedScalarValues = $books->collectValues(Values::CURRENT, FieldTypeMask::SCALAR);
$valuesWithRelations = $books->collectValues(Values::ALL, FieldTypeMask::ALL, true);
```

## Антипаттерны

### ❌ Путать `Values::ACTUAL` и `Values::CURRENT`
```php
// ПЛОХО
$book->setTitle('New title');
$snapshot = $books->collectValues(Values::ACTUAL, FieldTypeMask::SCALAR);
// в снимке старое значение, а не новое
```
**Почему плохо:** `ACTUAL` — значения из базы, `CURRENT` — изменения текущего
сеанса; для проверки несохранённых данных нужен второй режим.
**Как надо:** выбирать `Values::CURRENT` для изменений и `Values::ALL`, когда
нужны оба набора.

### ❌ Ждать от `collectValues()` плоский массив скаляров
**Почему плохо:** без маски метод возвращает и вложенные значения отношений,
поэтому структура получается глубже, чем ожидается.
**Как надо:** передавать `FieldTypeMask::SCALAR` для плоского результата и
`$recursive = true` только когда нужны связанные объекты.

## Чек-лист

- [ ] Режим `Values` выбран по источнику нужных значений?
- [ ] `FieldTypeMask::SCALAR` передан, если нужен плоский массив?
- [ ] `$recursive = true` передаётся только когда нужны связанные объекты?
- [ ] Для составного ключа учтено, что ключ массива — JSON-строка?

## Связанные разделы

- @docs/orm/collections/collection-values.md — `get*List()` и `get*Collection()`.
- @docs/orm/objects/object-collect-values.md — `collectValues()` объекта.
- @docs/orm/objects/object-states.md — состояния объекта.
