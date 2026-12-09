---
title: "Чтение и установка связи через Reference"
description: "Как получить связанный объект через getPublisher(), установить связь setPublisher() и сохранить её; зачем нужен wakeUpObject и select связанного поля."
ai_summary: "Связанный объект читают методом getPublisher(), если поле PUBLISHER выбрано в select. Связь устанавливают через setPublisher() с объектом издательства и фиксируют save(); wakeUpObject создаёт объект по ключу без запроса."
tags: [bitrix, d7, orm, relations, reference, getpublisher]
---

# Чтение и установка связи через Reference

## Описание

Чтобы получить объект сущности `Publisher` через объект `Book`, используют метод
`getPublisher()`. Связанное издательство должно быть выбрано в запросе: в
`select` перечисляют `'PUBLISHER'` вместе с полями книги. Тогда ORM загружает
связанные данные в том же запросе.

Чтобы установить связь между книгой и издательством, передайте объект
`Publisher` в сеттер `setPublisher()`. Значение поля `PUBLISHER_ID` заполнится
автоматически. Изменение существует только в памяти: чтобы оно попало в базу,
вызовите `save()`.

Если нужен только объект с известным первичным ключом, применяйте
`wakeUpObject()`. Метод создает объект с заданным первичным ключом без загрузки
данных из базы.

## Границы

- Покрывает: `getPublisher()`, `setPublisher()`, `wakeUpObject()` и выборку связи через `select` с `PUBLISHER`.
- Не покрывает: описание поля `Reference` и представление связи в массивах.
- Смежное — `@docs/orm/entity-relations/reference-relation.md` — описание `Reference`; `@docs/orm/entity-relations/reference-array-result.md` — связь в массивах.

## Как выбрать

- Нужен только объект по известному ключу — `wakeUpObject()` без запроса.
- Нужны актуальные данные — `getByPrimary()` и `fetchObject()`.

## Параметры

- `getPublisher()` — возвращает связанный объект издательства.
- `setPublisher($publisher)` — устанавливает связь и заполняет `PUBLISHER_ID`.
- `wakeUpObject($primary)` — объект с ключом без запроса к базе.
- `'select' => ['*', 'PUBLISHER']` — выбирает поля книги и связь.

## Пример

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1, [
    'select' => ['*', 'PUBLISHER'], // Выбор всех полей книги и связанных данных издательства
])->fetchObject();

echo $book->getPublisher()->getTitle(); // Вывод названия издательства
// Ожидаемый вывод: Publisher Title 253
```

```php
// Инициализация объекта издательства
$publisher = \SomePartner\MyBooksCatalog\PublisherTable::wakeUpObject(253);
// Метод wakeUpObject создает объект с заданным первичным ключом без загрузки данных из базы

// Инициализация объекта книги
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)->fetchObject();
// Метод getByPrimary загружает объект книги с первичным ключом 1 из базы данных

// Установка значения объекта издательства для книги
$book->setPublisher($publisher);
// Метод setPublisher устанавливает связь между книгой и издательством

// Сохранение изменений в базе данных
$book->save();
// Метод save сохраняет изменения в объекте книги, включая обновленную связь с издательством
```

## Антипаттерны

### ❌ Устанавливать связь без `save()`
```php
// ПЛОХО
$book->setPublisher($publisher);
// связь осталась только в памяти
```
**Почему плохо:** сеттер меняет объект в текущем сеансе; база данных не
обновится, и после перезагрузки связь будет прежней.
**Как надо:** завершать изменение вызовом `$book->save()`.

### ❌ Передавать в `setPublisher()` скалярный идентификатор
```php
// ПЛОХО
$book->setPublisher(253);
```
**Почему плохо:** сеттер связи ожидает объект издательства, а не число; тип
значения не соответствует полю отношения.
**Как надо:** передавать объект: `PublisherTable::wakeUpObject(253)` или
загруженный `Publisher`.

### ❌ Рассчитывать на связанные поля в массиве без `PUBLISHER` в `select`
```php
// ПЛОХО
$row = BookTable::getByPrimary(1, ['select' => ['*']])->fetch();
echo $row['PUB_TITLE']; // ключа нет
```
**Почему плохо:** `'*'` выбирает поля только текущей сущности; в массиве не
будет ни длинных имён связанных полей, ни алиасов.
**Как надо:** явно добавлять связь в `select`: `['*', 'PUB_' => 'PUBLISHER']`.

## Чек-лист

- [ ] В `select` перечислена связь `PUBLISHER`, если код читает `getPublisher()`?
- [ ] В `setPublisher()` передан объект, а не скалярный идентификатор?
- [ ] После `setPublisher()` вызывается `save()`?
- [ ] Связанные поля массива читаются только при явной связи в `select`?
- [ ] `wakeUpObject()` применяется к ключу, существование которого известно?

## Связанные разделы

- @docs/orm/entity-relations/reference-relation.md — описание поля `Reference`.
- @docs/orm/entity-relations/reference-array-result.md — связь в массивах.
- @docs/orm/objects/save-object.md — сохранение объекта.
