---
title: "ErrorCollection и Result в контроллерах и ORM"
description: "Работа с коллекцией ошибок: add, setError, getErrorByCode, перебор. Передача ошибок Result в контроллер и проверка результатов add, update, delete в ORM."
ai_summary: "ErrorCollection хранит ошибки и позволяет получить их по коду. В контроллере ошибки результата передают через addErrors($result->getErrors()) и возвращают null. Операции ORM возвращают AddResult, UpdateResult и DeleteResult, у которых проверяют isSuccess()."
tags: [bitrix, d7, errors, errorcollection, orm, controllers]
---

# ErrorCollection и Result в контроллерах и ORM

## Описание

Класс `ErrorCollection` внутри объекта `Result` собирает ошибки и управляет ими. При необходимости можно работать с этой коллекцией напрямую.

Методы класса: `add(array $errors)` добавляет ошибки, `getErrorByCode($code)` получает ошибку по коду, `setError(Error $error)` добавляет одну ошибку. Коллекция итерируема, поэтому ошибки можно перебрать циклом и вывести код и сообщение.

Если сервис возвращает `Result`, проверьте `isSuccess()` внутри действия контроллера `Bitrix\Main\Engine\Controller`. При ошибке вызовите `$this->addErrors($result->getErrors())` и завершите действие через `return null`. Метод `Controller::addErrors()` добавляет ошибки результата в коллекцию контроллера, а стандартный JSON-ответ включит их в поле `errors` и получит статус `error`.

Передавайте объекты ошибок из `getErrors()`. Метод `getErrorMessages()` возвращает строки, которые не подходят для `Controller::addErrors()`.

Методы `Bitrix\Main\ORM\Data\DataManager` возвращают специализированные объекты результата: `add()` — `AddResult`, `update()` — `UpdateResult`, `delete()` — `DeleteResult`. Эти классы наследуют `Bitrix\Main\Result` через `Bitrix\Main\ORM\Data\Result`. Проверяйте `isSuccess()`, получайте объекты ошибок через `getErrors()`. После успешного добавления `AddResult::getId()` возвращает идентификатор созданной записи.

## Параметры

- `add(array $errors)` — добавить ошибки.
- `getErrorByCode($code)` — получить ошибку по коду.
- `setError(Error $error)` — добавить одну ошибку.
- `Controller::addErrors(array $errors)` — передать ошибки в контроллер.
- `AddResult::getId()` — идентификатор созданной записи.

## Пример

```php
use Bitrix\Main\ErrorCollection;
use Bitrix\Main\Error;

$errorCollection = new ErrorCollection();

// Добавляем ошибки
$errorCollection->add([
    new Error('Первая ошибка', 'ERROR_1'),
    new Error('Вторая ошибка', 'ERROR_2')
]);

// Добавляем ошибку по одному
$errorCollection->setError(new Error('Третья ошибка', 'ERROR_3'));

// Получаем ошибку по коду
$error = $errorCollection->getErrorByCode('ERROR_2');
if ($error)
{
    echo 'Найдена ошибка: ' . $error->getMessage();
}
```

```php
$result = $service->create($data);
if (!$result->isSuccess())
{
    $this->addErrors($result->getErrors());

    return null;
}
```

## Антипаттерны

### ❌ Передача `getErrorMessages()` в `addErrors()`
**Почему плохо:** метод ожидает объекты `Error`, а получает строки, поэтому ответ контроллера формируется некорректно.
**Как надо:** передавать `$result->getErrors()`.

### ❌ Получение данных без проверки `isSuccess()`
**Почему плохо:** при ошибке данные отсутствуют, и код падает на `null` или пустом массиве.
**Как надо:** сначала проверять `isSuccess()`, затем читать `getData()`.

## Связанные разделы

- @docs/framework/results-and-errors/result-class.md — объект `Result`.
- @docs/framework/controllers/errors.md — ответ контроллера с ошибками.
- @docs/orm/entity-operations/crud-update-delete.md — результаты операций ORM.
