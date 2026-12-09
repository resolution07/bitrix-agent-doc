---
title: "Результат операции: класс Result"
description: "Bitrix\\Main\\Result: данные и ошибки в одном объекте, методы isSuccess, getData, getErrorMessages, типизированный наследник результата."
ai_summary: "Result хранит данные и ошибки одновременно. setData() сохраняет данные, isSuccess() проверяет успех, addError() и addErrors() добавляют ошибки, getErrorMessages() возвращает тексты. Для больших наборов данных создают наследник с типизированными свойствами."
tags: [bitrix, d7, result, errors, validation]
---

# Результат операции: класс Result

## Описание

При разработке веб-приложений, которые выполняют не только CRUD-операции, важно правильно передавать результаты работы и ошибки. Для передачи результата обычно используют массивы или объекты данных DTO, а ошибки передают через исключения. У такого подхода есть особенности: массивы не дают типизации и контроля содержимого, а исключения не позволяют передать несколько ошибок сразу, например, когда при проверке данных несколько полей неверны.

Используйте объект результата `\Bitrix\Main\Result` — он позволяет передавать данные и ошибки одновременно.

Методы класса: `setData($data)` сохраняет данные результата, `isSuccess()` проверяет успешность операции, `getError()` возвращает первую ошибку, `getErrors()` — ошибки, `getErrorMessages()` — сообщения об ошибках, `getErrorCollection()` — коллекцию ошибок, `getData()` — данные, `addErrors(array $errors)` добавляет несколько ошибок, `addError(Error $error)` — одну.

По умолчанию данные представлены в виде обычного массива, и отсутствие строгой типизации может привести к проблемам. Если нужно передать большой объем данных, создайте класс-наследник от объекта результата и используйте свойства и методы `get`, `set`, чтобы добавить конкретные и типизированные данные.

## Границы

- Покрывает: `Bitrix\Main\Result` — `setData()`, `isSuccess()`, `getData()`, `addError()`, `addErrors()`, `getErrorMessages()`, наследник с типизированными данными.
- Не покрывает: `ErrorCollection` и результаты операций ORM.
- Смежное — `@docs/framework/results-and-errors/error-collection.md`, `@docs/orm/entity-operations/crud-add.md`.

## Как выбрать

- Операция возвращает данные и несколько ошибок — `Result`.
- Нужны типизированные данные большого объема — наследник `Result` с `get` и `set`.
- Ошибок несколько и они ожидаемы — `Result`; непредвиденный сбой — исключение.

## Параметры

- `setData($data)` / `getData()` — данные результата.
- `isSuccess()` — успешна ли операция.
- `addError(Error $error)` / `addErrors(array $errors)` — добавить ошибки.
- `getErrors()` / `getErrorMessages()` / `getError()` — получить ошибки.
- `getErrorCollection()` — коллекция ошибок.

## Пример

```php
use Bitrix\Main\Result;
use Bitrix\Main\Error;

function updateUserData(int $userId, array $fields): Result
{
    $result = new Result();

    if ($userId <= 0)
    {
        $result->addError(new Error('Неверный ID пользователя', 'INVALID_USER_ID'));
        return $result;
    }

    // Обновляем данные
    $updateResult = someUpdateFunction($userId, $fields);

    if ($updateResult === false)
    {
        $result->addError(new Error('Ошибка при обновлении данных', 'UPDATE_FAILED'));
    }
    else
    {
        $result->setData(['UPDATED_FIELDS' => $fields]);
    }

    return $result;
}
```

## Антипаттерны

### ❌ Возврат `true`/`false` вместо `Result`
**Почему плохо:** вызывающий код не получает ни данных, ни причины ошибки, и вынужден проверять состояние другими способами.
**Как надо:** возвращать `Result` с данными и ошибками.

### ❌ Исключение для нескольких ошибок валидации
**Почему плохо:** исключение несет только одну ошибку, поэтому пользователь исправляет поля по одному.
**Как надо:** собирать все ошибки в `Result` и возвращать их списком.

## Чек-лист

- [ ] Функция возвращает `Result`, а не `true` или `false`?
- [ ] Ошибки добавлены через `addError()` или `addErrors()` с кодами?
- [ ] Перед `getData()` проверяется `isSuccess()`?
- [ ] Для большого набора данных создан типизированный наследник `Result`?
- [ ] Все ошибки валидации собраны в одном `Result`?

## Связанные разделы

- @docs/framework/results-and-errors/error-collection.md — `ErrorCollection` и применение в контроллерах.
- @docs/framework/validation/validation-basics.md — результат валидации.
- @docs/orm/entity-operations/crud-add.md — результаты операций ORM.
