---
title: "Работа с результатом запроса: fetch, конвертеры и модификаторы"
description: "Объект Bitrix\\Main\\DB\\Result: итерация, fetch и fetchRaw, конвертеры столбцов, модификаторы выборки и дополнительные методы результата."
ai_summary: "Выполнение запроса на чтение возвращает Result, который можно обходить как итератор или читать через fetch(). fetch() преобразует типы по настройкам системы, fetchRaw() возвращает исходные данные. Конвертеры меняют отдельные столбцы, модификаторы — всю строку. Result поддерживает только последовательное чтение."
tags: [bitrix, d7, database, result, fetch, converter]
---

# Работа с результатом запроса

## Описание

Выполнение запроса на чтение возвращает объект `\Bitrix\Main\DB\Result`,
который предоставляет несколько способов работы с данными: обход как итератор
и построчное чтение через `fetch()`.

`fetch()` автоматически преобразует данные согласно настройкам системы, а
`fetchRaw()` возвращает данные в оригинальном формате. Конвертеры столбцов и
модификаторы выборки позволяют преобразовывать данные перед использованием.

## Границы

- Покрывает: `Result`, `fetch()`, `fetchRaw()`, `setConverters()`, `addFetchDataModifier()`, `getSelectedRowsCount()`, `getResource()` и `getFields()`.
- Не покрывает: выполнение SELECT-запросов и параметр `$binds`.
- Смежное — `@docs/database/query-execution/select-queries.md`, `@docs/database/query-execution/query-binds.md`.

## Как выбрать

- Нужны типизированные значения — `fetch()`.
- Нужны исходные значения — `fetchRaw()`.
- Нужно преобразовать столбец — `setConverters()`, всю строку — `addFetchDataModifier()`.

## Параметры

- `setConverters()` — принимает массив `'COLUMN' => callable` и преобразует
  значение отдельного столбца.
- `addFetchDataModifier()` — принимает `callable(array $row): array` и
  обрабатывает всю строку выборки.
- `getSelectedRowsCount()` — количество выбранных строк.
- `getResource()` — объект драйвера БД, например `mysqli_result` для MySQL.
- `getFields()` — список полей в результате.

## Пример

Обход результата как итератора и построчное чтение:

```php
$result = $db->query('SELECT * FROM b_user');
foreach ($result as $row)
{
    $id = $row['ID'];
}
```

```php
while ($row = $result->fetch())
{
    $id = $row['ID'];
}
```

Разница между `fetch()` и `fetchRaw()`:

```php
// fetch() — с преобразованием типов
$row = $result->fetch();
// [
//    'ID' => 1,
//    'ACTIVE' => 'Y',
//    'DATE_REGISTER' => Bitrix\Main\Type\DateTime Object
// ]

// fetchRaw() — оригинальные данные
$row = $result->fetchRaw();
// [
//    'ID' => 1,
//    'ACTIVE' => 'Y',
//    'DATE_REGISTER' => '2021-12-29 09:50:14'
// ]
```

Конвертер столбца и модификатор выборки:

```php
$resultIterator = \Bitrix\Main\Application::getConnection()->query(
    'SELECT ID, ACTIVE, DATE_REGISTER FROM b_user'
);

// Конвертер для столбца DATE_REGISTER (преобразует строку в timestamp)
$resultIterator->setConverters([
    'DATE_REGISTER' => static fn($value) => $value ? strtotime($value) : null,
]);

// Модификатор добавляет поле ACTIVE_BOOL (true/false на основе ACTIVE)
$resultIterator->addFetchDataModifier(static function(array $row) {
    $row['ACTIVE_BOOL'] = $row['ACTIVE'] === 'Y';
    return $row;
});
```

## Антипаттерны

### ❌ Повторное чтение одного объекта `Result`

**Почему плохо:** `Result` поддерживает только последовательное чтение —
после прохода по результатам повторный запрос данных невозможен.
**Как надо:** сохранять нужные строки в массив при первом проходе либо
выполнять запрос повторно.

### ❌ Использование `fetch()` там, где нужны исходные значения

**Почему плохо:** `fetch()` применяет конвертеры и преобразование типов, поэтому
сырые значения (например, строковая дата) будут потеряны.
**Как надо:** для оригинального формата использовать `fetchRaw()`.

## Чек-лист

- [ ] Результат читается один раз, без повторного обхода?
- [ ] Для исходных данных используется `fetchRaw()`?
- [ ] Конвертеры заданы до чтения строк?
- [ ] Модификатор возвращает массив строки?
- [ ] Для количества строк используется `getSelectedRowsCount()`?

## Связанные разделы

- @docs/database/query-execution/select-queries.md — выполнение SELECT-запросов.
- @docs/database/query-execution/query-binds.md — параметр `$binds`.
- @docs/database/sql-helper-and-expression/sqlexpression-placeholders.md — построение SQL-выражений.
