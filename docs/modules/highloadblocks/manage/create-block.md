---
title: "Создание и удаление Highload-блока"
description: "Имена NAME и TABLE_NAME, HighloadBlockTable::add с проверкой существования, создание таблицы и необратимое удаление блока."
ai_summary: "NAME содержит латиницу и цифры до 100 символов без окончания Table, TABLE_NAME — строчные буквы, цифры и подчеркивание до 64 символов. add создает описание и таблицу, при ошибке удаляет описание. delete удаляет записи, поля, файлы и правила."
tags: [bitrix, highloadblock, manage, create, delete, table]
---

# Создание и удаление Highload-блока

## Описание

Перед созданием блока задайте значения `NAME` и `TABLE_NAME`. `NAME` — имя
ORM-объекта: начинается с заглавной латинской буквы, содержит только латинские
буквы и цифры и не превышает 100 символов. Окончание `Table` и имя `Collection`
без учета регистра использовать нельзя. `TABLE_NAME` содержит только строчные
латинские буквы, цифры и знак подчеркивания, не более 64 символов.

Оба имени должны быть уникальными. Для `TABLE_NAME` модуль также проверяет, что
таблица с таким именем отсутствует в базе данных.

Перед созданием блока проверьте, существует ли блок с таким же именем. Такая
проверка делает установочный или миграционный скрипт повторно запускаемым и
не создает дубликат.

Метод `add()` возвращает `AddResult`. После успешного сохранения описания модуль
создает таблицу записей с системным полем `ID`. Если таблицу создать не удалось,
модуль удаляет добавленное описание и записывает ошибку в результат.

Метод `delete()` удаляет описание, записи, пользовательские поля, связанные
файлы, локализованные названия, правила доступа и таблицы хранения. Операция
необратима.

## Границы

- Покрывает: требования к `NAME` и `TABLE_NAME`, `HighloadBlockTable::add()`, создание таблицы и необратимый `delete()`.
- Не покрывает: создание пользовательских полей и переименование блока.
- Поля — `@docs/modules/highloadblocks/manage/custom-fields.md`; переименование — `@docs/modules/highloadblocks/manage/list-and-localize.md`.

## Параметры

- `NAME` — имя ORM-объекта, до 100 символов.
- `TABLE_NAME` — имя таблицы, до 64 символов.
- `HighloadBlockTable::add(array $fields)` — `AddResult`.
- `HighloadBlockTable::delete(int $id)` — `DeleteResult`.
- `getById($id)->fetch()` — описание или `false`.

## Пример

```php
use Bitrix\Highloadblock\HighloadBlockTable;

$highloadBlock = HighloadBlockTable::getList([
    'select' => ['ID', 'NAME', 'TABLE_NAME'],
    'filter' => ['=NAME' => 'ProductColor'],
    'limit' => 1,
])->fetch();

if ($highloadBlock)
{
    $highloadBlockId = (int)$highloadBlock['ID'];
}
else
{
    $result = HighloadBlockTable::add([
        'NAME' => 'ProductColor',
        'TABLE_NAME' => 'product_color',
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }

    $highloadBlockId = (int)$result->getId();
}
```

```php
$result = HighloadBlockTable::delete($highloadBlockId);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Безусловный `add()` в установочном скрипте
**Почему плохо:** повторный запуск создает ошибку или дубликат блока.
**Как надо:** искать блок по стабильному `NAME` и создавать только при отсутствии.

### ❌ Удаление блока без резервной копии
**Почему плохо:** `delete()` удаляет записи, файлы и настройки без возможности восстановления.
**Как надо:** сохранить структуру и данные, остановить процессы, затем удалять.

### ❌ Использование окончания `Table` в `NAME`
**Почему плохо:** модуль отклоняет такое имя, потому что окончание участвует в формировании имени класса данных.
**Как надо:** задавать имя без `Table`, например `ProductColor`.

## Чек-лист

- [ ] `NAME` не оканчивается на `Table` и не равен `Collection`?
- [ ] `TABLE_NAME` содержит только строчные латинские буквы, цифры и подчеркивание?
- [ ] Перед `add()` блок ищется по стабильному `NAME`?
- [ ] Результат `add()` проверяется через `isSuccess()` до использования идентификатора?
- [ ] Перед `delete()` сохранены структура и данные блока?

## Связанные разделы

- @docs/modules/highloadblocks/manage/list-and-localize.md — получение и переименование.
- @docs/modules/highloadblocks/manage/custom-fields.md — создание полей.
- @docs/modules/highloadblocks/manage/export-import.md — перенос структуры.
- @docs/modules/highloadblocks/architecture/layers.md — связь метаданных.
