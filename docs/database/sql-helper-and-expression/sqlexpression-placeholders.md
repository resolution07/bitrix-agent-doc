---
title: "SqlExpression: плейсхолдеры и безопасное построение запросов"
description: "SqlExpression в Bitrix: плейсхолдеры ?, ?s, ?i, ?f, ?#, ?v, компиляция выражения и обработка NULL и дат при построении SQL."
ai_summary: "SqlExpression строит SQL через плейсхолдеры и экранирует значения при компиляции. Плейсхолдеры: ? — авто, ?s — строка, ?i — целое, ?f — float, ?# — имя столбца, ?v — значение из вставляемой строки. Выражение компилируют через compile() или приведением к строке. NULL превращает в NULL все плейсхолдеры, кроме ?#."
tags: [bitrix, d7, database, sqlexpression, placeholders, sql-injection]
---

# SqlExpression: плейсхолдеры и безопасное построение запросов

## Описание

SqlExpression использует специальные метки — плейсхолдеры. При компиляции
запроса плейсхолдеры заменяются на экранированные значения для предотвращения
SQL-инъекций. Объект можно передать в методы соединения и ORM вместо
SQL-строки.

## Границы

- Покрывает: класс `SqlExpression` — плейсхолдеры `?`, `?s`, `?i`, `?f`, `?#`, `?v`, `compile()` и экранирование значений при компиляции.
- Не покрывает: экранирование через `SqlHelper`, параметр `$binds` и пакетные upsert-запросы.
- Смежное — `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md` — `quote()` и `forSql()`; `@docs/database/query-execution/query-binds.md` — параметр `$binds`.

## Как выбрать

- Если подставляется значение — `?s`, `?i` или `?f`, а `?#` только для идентификаторов.
- Если подставляется имя таблицы или столбца — `?#`, а не `?s`.
- Если значение берется из вставляемой строки при upsert — `?v`.
- Если подставляется дата — базовый `?` форматирует сам, `?s` дает строковое представление.

## Параметры

- `?` — автоматическое преобразование.
- `?s` — строка.
- `?i` — целое число.
- `?f` — число с плавающей точкой.
- `?#` — имя столбца.
- `?v` — значение столбца из добавляемой строки при обновлении существующей
  записи.
- `compile()` — явная компиляция; приведение к строке делает то же самое.

## Пример

```php
use Bitrix\Main\Application;
use Bitrix\Main\DB\SqlExpression;

$sql = new SqlExpression('SELECT * FROM b_user');
$result = Application::getConnection()->query($sql);
```

```php
echo $sql->compile(); // Явный вызов компиляции
echo (string)$sql;    // Неявное преобразование в строку
```

```php
use Bitrix\Main\DB\SqlExpression;
use Bitrix\Main\Type\Date;

$sql = new SqlExpression(
    // Шаблон SQL-запроса с плейсхолдерами для безопасной подстановки параметров
    'SELECT * FROM ?# WHERE (ID = ?i OR ID > ?f) AND `NAME` = ?s AND DATE_REGISTER > ?',

    // Параметры, которые будут подставлены вместо плейсхолдеров:
    'b_user',       // ?# — имя таблицы (экранируется как идентификатор)
    1,              // ?i — целочисленное значение (ID = 1)
    1.23,           // ?f — число с плавающей точкой (ID > 1.23)
    'admin',        // ?s — строковое значение (NAME = 'admin', с экранированием)
    new Date('01.01.2024') // ? — объект даты (DATE_REGISTER > '2024-01-01')
);
```

Результат:

```sql
SELECT * FROM `b_user` WHERE (ID = 1 OR ID > 1.23) AND `NAME` = 'admin' AND DATE_REGISTER > '2024-01-01'
```

Обновление значением из добавляемой строки:

```php
use Bitrix\Main\DB\SqlExpression;

$sql = new SqlExpression('?# = ?v', 'CNT', 'CNT');
echo $sql->compile();
```

Результат компиляции для MySQL:

```sql
`CNT` = VALUES(`CNT`)
```

`NULL` преобразует в `NULL` все плейсхолдеры, кроме `?#`:

```php
$sql = new SqlExpression(
    'SELECT * FROM ?# WHERE ID = ?i OR NAME = ?',
    null,
    null,
    null
);
```

```sql
SELECT * FROM `` WHERE ID = NULL OR NAME = NULL
```

Даты: базовый `?` форматирует автоматически, `?s` дает строковое представление.

```php
use Bitrix\Main\DB\SqlExpression;
use Bitrix\Main\Type\Date;
use Bitrix\Main\Type\DateTime;

$sql = new SqlExpression(
    'WHERE (DATE = ? OR DATE_TIME = ?)
     AND (DATE = ?s OR DATE_TIME = ?s)',
    new Date('01.01.2024'),
    new DateTime('01.01.2024'),
    new Date('01.01.2024'),
    new DateTime('01.01.2024')
);
```

## Антипаттерны

### ❌ Конкатенация значений вместо плейсхолдеров

**Почему плохо:** при конкатенации значения попадают в SQL без экранирования —
это прямой путь к SQL-инъекции.
**Как надо:** передавать значения отдельными аргументами `SqlExpression` с
плейсхолдерами `?s`, `?i`, `?f`.

### ❌ Плейсхолдер `?#` для значений

**Почему плохо:** `?#` экранирует идентификатор, а не строку; значение будет
неверно интерпретировано.
**Как надо:** для значений использовать `?s`, `?i`, `?f` или `?`.

## Чек-лист

- [ ] Все значения переданы отдельными аргументами `SqlExpression`, без конкатенации в шаблон?
- [ ] Для строк и чисел выбраны `?s`, `?i` или `?f`, а `?#` используется только для имен?
- [ ] Даты переданы объектами `Date` или `DateTime`, а не строками?
- [ ] Выражение скомпилировано через `compile()` или приведение к строке до передачи в запрос?
- [ ] Плейсхолдер `?v` используется только в обновлении при upsert?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — экранирование через SqlHelper.
- @docs/database/sql-helper-and-expression/sqlhelper-batch-merge.md — `prepareMerge` и вычисляемые поля.
- @docs/database/query-execution/query-binds.md — параметр `$binds`.
