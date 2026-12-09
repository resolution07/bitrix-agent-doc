---
title: "Ошибки в контроллере"
description: "Как вернуть ошибку из действия контроллера через addError, как выглядит стандартный JSON-ответ и зачем нужен режим разработки exception_handling."
ai_summary: "Ошибка добавляется объектом Bitrix\\Main\\Error через addError(). Контроллер возвращает JSON со статусом error, data null и списком errors с message и code. Для отладки включают debug в секции exception_handling, но не на рабочем сайте."
tags: [bitrix, controllers, errors, json, exception-handling]
---

# Ошибки в контроллере

## Описание

Чтобы вернуть ошибку в стандартном JSON-ответе, добавьте объект `Bitrix\Main\Error` через `addError()`. После добавления ошибки действие обычно возвращает `null`: контроллер формирует ответ со статусом `error`, а данные не передаются.

Ответ при ошибке содержит поле `errors` с массивом объектов. Каждый объект включает `message` — понятное пользователю сообщение — и `code` — машинный код ошибки. Код нужен, чтобы клиент мог обработать конкретный случай, не разбирая текст.

Если ошибок несколько, добавляйте их по одной через `addError()` или передайте массив ошибок результата через `addErrors($result->getErrors())`. Второй способ используют, когда сервис возвращает `Bitrix\Main\Result`.

Для отладки включите режим разработки в `/bitrix/.settings.php`: в секции `exception_handling` установите `debug => true`. В этом режиме система добавляет в ошибки стек вызовов. Не включайте этот режим на рабочем сайте: стек вызовов, пути файлов и другие конфиденциальные данные становятся видны пользователю.

## Границы

- Покрывает: `addError()`, `addErrors()`, объект `Bitrix\Main\Error`, JSON со `status`, `data`, `errors`, режим `debug` в секции `exception_handling`.
- Не покрывает: класс `Result` и коллекцию ошибок, остальные форматы ответов контроллера.
- Смежное — `@docs/framework/results-and-errors/result-class.md`, `@docs/framework/controllers/responses.md`.

## Как выбрать

- Ожидаемая ошибка проверки — `addError()` с кодом и `return null`.
- Сервис вернул `Result` с ошибками — `addErrors($result->getErrors())`.
- Нужен стек вызовов при отладке — включайте `debug` только локально.

## Параметры

- `addError(Error $error)` — добавить одну ошибку.
- `addErrors(array $errors)` — добавить несколько ошибок.
- `new Error($message, $code)` — объект ошибки с текстом и кодом.
- `exception_handling.value.debug` — режим разработки, только для отладки.

## Пример

```php
public function errorAction(int $id): ?array
{
    if ($id <= 0)
    {
        $this->addError(new \Bitrix\Main\Error('Iblock id is required', 'IBLOCK_ID_REQUIRED'));

        return null;
    }

    return [
        'success' => true,
    ];
}
```

```json
{
    "status": "error",
    "data": null,
    "errors": [
        {
            "message": "Iblock id is required",
            "code": "IBLOCK_ID_REQUIRED"
        }
    ]
}
```

## Антипаттерны

### ❌ `debug => true` на рабочем сайте
**Почему плохо:** пользователю раскрываются стек вызовов, пути файлов и внутренние детали приложения.
**Как надо:** держать `debug` выключенным в production и анализировать ошибки по логам.

### ❌ Выброс исключения вместо `addError()` для ожидаемой ошибки
**Почему плохо:** клиент получает нестандартный ответ или 500, и ошибку нельзя показать рядом с полем формы.
**Как надо:** для проверяемых ситуаций добавлять `Error` с кодом, а исключения оставлять для непредвиденных сбоев.

## Чек-лист

- [ ] Ошибка добавлена через `addError()` с осмысленным машинным `code`?
- [ ] После `addError()` действие возвращает `null`?
- [ ] `debug => true` выключен на рабочем сайте?
- [ ] Массив ошибок взят из `getErrors()`, а не из `getErrorMessages()`?
- [ ] Для непредвиденных сбоев оставлено исключение, а не `addError()`?

## Связанные разделы

- @docs/framework/results-and-errors/result-class.md — объект `Result`.
- @docs/framework/settings/db-and-errors.md — секция `exception_handling`.
- @docs/framework/controllers/responses.md — форматы ответов.
