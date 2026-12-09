---
title: "Совместимость схемы данных с PostgreSQL"
description: "Как писать код и схему, совместимые с PostgreSQL: квотирование идентификаторов, типы колонок, имена индексов, конвертация install.sql и строковые литералы."
ai_summary: "Перед миграцией проверяют сторонние модули и доработки. PostgreSQL приводит неквотированные идентификаторы к нижнему регистру, поэтому идентификаторы квотируют через SqlHelper::quote(). timestamp заменяют на datetime, enum на char, char на varchar; unsigned расширяют до int8. Имена индексов уникальны в схеме, install.sql конвертируют mysql_to_pgsql.php, строковые литералы — только в одинарных кавычках."
tags: [bitrix, database, postgresql, schema, quoting, index, install-sql]
---

# Совместимость схемы данных с PostgreSQL

## Описание

Перед миграцией на PostgreSQL проверьте сторонние модули и доработки проекта.
Найдите прямые SQL-запросы, замените специфичные функции MySQL и используйте
совместимые методы Bitrix Framework. Встроенный мигратор предназначен только
для основного продукта и не работает со сторонними решениями.

В PostgreSQL для квотирования идентификаторов используются двойные кавычки.
PostgreSQL преобразует все неквотированные идентификаторы к нижнему регистру и
ищет их в метаданных базы. При чтении результата через `fetch()` драйвер
PostgreSQL возвращает имена колонок в верхнем регистре.

## Границы

- Покрывает: квотирование `SqlHelper::quote()`, типы колонок, имена индексов, `install/db/pgsql`, `install.sql` и строковые литералы.
- Не покрывает: замену функций и конструкций запросов.
- Смежное — `@docs/database/postgresql/compatible-code-functions.md`, `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md`.

## Как выбрать

- MySQL-код использует обратные кавычки — заменить на `SqlHelper::quote()`.
- Квотирование не требуется — убрать его, чтобы PostgreSQL привел имя к нижнему регистру.
- Нужен `install.sql` для PostgreSQL — конвертировать через `mysql_to_pgsql.php`.

## Параметры

- `SqlHelper::quote()` — квотирование идентификаторов.
- Типы колонок: `timestamp` → `datetime`, `enum` → `char`, `char` → `varchar`
  для строк переменной длины.
- `unsigned` в PostgreSQL отсутствует: `unsigned smallint` → `int`,
  `unsigned int` → `int8`.
- Имена индексов: `ux_` для уникальных, `tx_` для полнотекстовых, `ix_` для
  остальных; максимальная длина — 63 символа.
- `install/db/pgsql` — каталог SQL-файлов PostgreSQL.

## Пример

Неквотированный `ID` в запросе будет приведен к нижнему регистру, найден в
метаданных, и `fetch()` вернет значение под ключом `ID`. Запрос с `"ID"`
завершится ошибкой, потому что колонки с таким именем нет.

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$sql = 'SELECT ' . $helper->quote('ID') . ' FROM ' . $helper->quote('test');
$result = $connection->query($sql);
```

Для MySQL код сформирует `SELECT `ID` FROM `test``, для PostgreSQL —
`SELECT "id" FROM "test"`.

Имена индексов в MySQL локальны для таблицы, в PostgreSQL должны быть
уникальны в схеме:

```sql
CREATE TABLE author (id int, name varchar(50), primary key (id), key ix_search(name));
CREATE TABLE book (id int, title varchar(50), primary key (id), key ix_search(title));
```

Конвертация `install.sql`:

```bash prompt="$"
$ cd mymodule
$ mkdir -p install/db/pgsql
$ cp install/db/mysql/uninstall.sql install/db/pgsql/uninstall.sql
$ php -f ../perfmon/tools/mysql_to_pgsql.php -- install/db/mysql/install.sql > install/db/pgsql/install.sql
```

Строковые литералы — только в одинарных кавычках; обратные косые черты
экранируйте через `SqlHelper::forSql()`:

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$result = $connection->query("SELECT '" . $helper->forSql('\\Bitrix') . "'");
```

## Антипаттерны

### ❌ Обратные кавычки для идентификаторов

**Почему плохо:** в PostgreSQL обратные кавычки не экранируют идентификаторы;
запрос завершится ошибкой.
**Как надо:** использовать `SqlHelper::quote()` или убрать квотирование, если
оно не требуется.

### ❌ Двойные кавычки для строковых литералов

**Почему плохо:** в PostgreSQL двойные кавычки означают идентификатор, а не
строку.
**Как надо:** использовать одинарные кавычки и `forSql()` для экранирования.

### ❌ Одинаковые имена индексов у разных таблиц

**Почему плохо:** в PostgreSQL имена индексов уникальны в рамках схемы, и
создание второго индекса с тем же именем упадет.
**Как надо:** включать в имя таблицу и столбцы, соблюдая префиксы и лимит
63 символа.

## Чек-лист

- [ ] Идентификаторы квотируются через `SqlHelper::quote()`, без обратных кавычек?
- [ ] Строковые литералы записаны в одинарных кавычках и экранированы `forSql()`?
- [ ] Имена индексов уникальны в схеме и не длиннее 63 символов?
- [ ] Типы колонок заменены: `timestamp` → `datetime`, `enum` → `char`, `unsigned` → `int` или `int8`?
- [ ] Сторонние модули проверены перед миграцией?

## Связанные разделы

- @docs/database/postgresql/compatible-code-functions.md — замена функций MySQL.
- @docs/database/postgresql/compatible-code-queries.md — замена конструкций запросов.
- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — `quote()` и `forSql()`.
