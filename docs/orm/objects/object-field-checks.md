---
title: "Проверка полей объекта: isFilled, isChanged, has"
description: "Проверка полей объекта ORM: isFilled() для загруженного значения, isChanged() для изменений сеанса и has() как объединение обоих."
ai_summary: "isFilled() проверяет наличие актуального значения из базы, isChanged() — было ли значение установлено в сеансе, has() эквивалентен isFilled() || isChanged(). Методы помогают понять, нужно ли дозаполнять объект."
tags: [bitrix, d7, orm, object, isfilled, ischanged, has]
---

# Проверка полей объекта: isFilled, isChanged, has

## Описание

В Bitrix Framework есть методы для проверки полей объектов. Они определяют,
заполнены ли поля, изменялись ли они или содержат значения. Это нужно, чтобы не
делать лишних запросов и правильно строить логику дозаполнения.

Метод `isFilled` проверяет, содержит ли объект актуальное значение из базы
данных. Актуальными считаются значения из методов `fetch*` и `wakeUp`. Если
объект восстановлен только по первичному ключу, поле не заполнено, пока его не
загрузят методом `fill`.

Метод `isChanged` определяет, было ли установлено новое значение в течение
сеанса. Объект может иметь исходное значение, а может и не иметь — это не повлияет
на дальнейшее поведение. Метод также применим к новым объектам, пока их значения
не сохранены в базе данных.

Метод `has` проверяет, есть ли в объекте какое-либо значение поля — актуальное из
базы данных или установленное в сеансе. Это эквивалентно
`isFilled() || isChanged()`.

## Параметры

- `isTitleFilled()` — `true`, если значение загружено из базы.
- `isTitleChanged()` — `true`, если значение установлено в текущем сеансе.
- `hasTitle()` — `true`, если значение загружено или установлено.
- `fillTitle()` — загружает значение из базы.

## Пример

```php
use SomePartner\MyBooksCatalog\Book;
// актуальными считаются значения из методов fetch* и wakeUp
// в примере при инициализации объекта передается только первичный ключ
$book = Book::wakeUp(1);
var_dump($book->isTitleFilled()); // false
$book->fillTitle();
var_dump($book->isTitleFilled()); // true
```

```php
use SomePartner\MyBooksCatalog\Book;
// объект может иметь исходное значение, а может и не иметь
// это не повлияет на дальнейшее поведение
$book = Book::wakeUp(['ID' => 1, 'TITLE' => 'Title 1']);
var_dump($book->isTitleChanged()); // false
$book->setTitle('New title 1');
var_dump($book->isTitleChanged()); // true
```

```php
use SomePartner\MyBooksCatalog\Book;

$book = Book::wakeUp(['ID' => 1, 'TITLE' => 'Title 1']);
$book->setIsArchived(true);
var_dump($book->hasTitle()); // true
var_dump($book->hasIsArchived()); // true
var_dump($book->hasIsbn()); // false
```

## Антипаттерны

### ❌ Использовать `has()` как проверку непустого значения
```php
// ПЛОХО
if (!$book->hasTitle()) { /* считаем, что названия нет */ }
```
**Почему плохо:** `has()` отвечает на вопрос «значение есть в объекте», а
загруженный `null` тоже считается значением.
**Как надо:** для проверки на пустоту сравнивать результат `getTitle()` с
`null`.

### ❌ Проверять `isFilled()` у нового объекта после `set()`
```php
// ПЛОХО
$book = new Book();
$book->setTitle('Title');
var_dump($book->isTitleFilled()); // false
```
**Почему плохо:** `isFilled()` относится к данным из базы, а значение только что
установлено в сеансе и ещё не сохранено.
**Как надо:** для такой проверки использовать `isTitleChanged()` или `hasTitle()`.

## Связанные разделы

- @docs/orm/objects/fill-object.md — дозагрузка полей.
- @docs/orm/objects/object-states.md — состояния объекта.
- @docs/orm/objects/read-object-values.md — чтение значений.
