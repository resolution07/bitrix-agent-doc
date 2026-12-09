---
title: "Как прочитать данные объекта"
description: "Чтение значений объекта ORM: get() и getTitle(), require() с исключением для незагруженного поля, remindActual() и свойство primary."
ai_summary: "getTitle() возвращает значение или null, если поле не загружено. requireTitle() выбрасывает SystemException для незагруженного поля, remindActualTitle() даёт исходное значение, primary — массив ключа только для чтения."
tags: [bitrix, d7, orm, object, get, require, remindactual]
---

# Как прочитать данные объекта

## Описание

Методы чтения данных позволяют получать значения полей, проверять их наличие и
отслеживать изменения. Для каждого поля есть именованный метод, например
`getTitle()`, и универсальный `get('TITLE')` — он нужен, когда имя поля хранится
в переменной.

Метод `get` возвращает значение поля или `null`, если поле отсутствует,
например если оно не указано в `select`. Это удобно для необязательных данных, но
опасно там, где значение обязательно: `null` не отличит «не загружено» от
«пусто».

Метод `require` возвращает значение поля. Если оно не было загружено из базы
данных и не устанавливалось в объекте, метод выбрасывает `SystemException`. Если
поле содержит `null`, метод возвращает `null`.

Метод `remindActual` позволяет отличить оригинальное значение от измененного,
но еще не сохраненного. Свойство `primary` реализовано как виртуальное свойство,
доступное только для чтения: оно возвращает значения первичного ключа.

## Границы

- Покрывает: `get()`, `require()`, `remindActual()`, свойство `primary` и разницу между текущим и исходным значением.
- Не покрывает: запись значений и чтение всех значений массивом.
- Смежное — `@docs/orm/objects/write-object-values.md` — запись значений; `@docs/orm/objects/object-collect-values.md` — все значения массивом.

## Как выбрать

- Поле обязательно — `requireTitle()`, чтобы поймать незагруженное значение.
- Поле необязательно — `getTitle()` с проверкой результата на `null`.
- Нужно исходное значение из базы — `remindActualTitle()`.

## Параметры

- `getTitle()` / `get('TITLE')` — значение или `null`.
- `requireTitle()` / `require('TITLE')` — значение или `SystemException`.
- `remindActualTitle()` / `remindActual('TITLE')` — исходное значение из базы.
- `primary` — массив значений первичного ключа, только для чтения.

## Пример

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
$title = $book->getTitle();
```

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
$title = $book->requireTitle();
```

В данном случае результат `requireTitle()` не будет отличаться от вызова
`getTitle()`, так как поле `TITLE` загружено. В следующем примере поле не
включено в выборку и его значение не устанавливалось, поэтому будет выброшено
исключение.

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1, ['select' => ['ID', 'PUBLISHER_ID', 'ISBN']])
    ->fetchObject()
;
$title = $book->requireTitle();
// SystemException: "TITLE value is required for further operations"
```

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
echo $book->getTitle(); // "Title 1"
$book->setTitle("New title");
echo $book->getTitle(); // "New title"
echo $book->remindActualTitle(); // "Title 1"
```

```php
$fieldName = 'TITLE';
$title = $book->get($fieldName);
$title = $book->require($fieldName);
$title = $book->remindActual($fieldName);
```

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
$primary = $book->primary; // ['ID' => 1]
$id = $book->getId(); // 1
```

## Антипаттерны

### ❌ Использовать `get()` для обязательного поля
```php
// ПЛОХО
$title = $book->getTitle();
if ($title === null) { /* непонятно: поле не загружено или пустое */ }
```
**Почему плохо:** `get()` возвращает `null` и когда поля нет в выборке, и когда
оно действительно пустое; ошибка в `select` остаётся незамеченной.
**Как надо:** для обязательных данных применять `requireTitle()` — он явно
сообщит о незагруженном поле.

### ❌ Ждать от `remindActual()` текущего значения
**Почему плохо:** метод возвращает исходное значение из базы, а не только что
установленное через `setTitle()`.
**Как надо:** для текущего значения использовать `getTitle()`, для исходного —
`remindActualTitle()`.

### ❌ Пытаться изменить `primary`
```php
// ПЛОХО
$book->primary = ['ID' => 2];
```
**Почему плохо:** свойство доступно только для чтения; первичный ключ
существующего объекта изменить нельзя.
**Как надо:** создавать новый объект и удалять старый.

## Чек-лист

- [ ] Для обязательных полей используется `require*()`, а не `get*()`?
- [ ] `get()` не используется там, где `null` означает «поле не загружено»?
- [ ] Исходное значение читается через `remindActual*()`, а не `get*()`?
- [ ] Свойство `primary` не изменяется напрямую?
- [ ] Поле присутствует в `select`, если читается через `require*()`?

## Связанные разделы

- @docs/orm/objects/object-collect-values.md — все значения массивом.
- @docs/orm/objects/object-runtime-fields.md — чтение `runtime`-полей.
- @docs/orm/objects/write-object-values.md — запись значений.
