---
title: "Сообщения об ошибках валидации"
description: "Параметр errorMessage, локализуемые сообщения через LocalizableMessage и phraseSrcFile, получение сработавшего валидатора из ValidationError."
ai_summary: "Текст ошибки задают параметром errorMessage в атрибуте. Для перевода передают LocalizableMessage с кодом фразы и phraseSrcFile, а языковой файл кладут в lang/<код языка>. Ошибка ValidationError хранит сработавший валидатор в failedValidator."
tags: [bitrix, validation, errors, localization, errormessage]
---

# Сообщения об ошибках валидации

## Описание

В параметре `errorMessage` можно указать текст, который валидатор вернет при ошибке. Без этого параметра валидатор возвращает стандартное сообщение, например «Значение поля должно быть не меньше, чем 1».

Если сообщение должно зависеть от языка, передайте в параметр `errorMessage` объект `LocalizableMessage`. Параметр `phraseSrcFile` задает PHP-файл, которому принадлежит фраза. Создайте для него языковой файл в каталоге `lang/<код языка>` с сохранением относительного пути и определите в нем элемент массива `$MESS` с указанным кодом.

Результат валидации хранит ошибки `\Bitrix\Main\Validation\ValidationError`. Каждая ошибка содержит свойство `failedValidator`, а получить его можно методом `getFailedValidator()`. Это нужно, когда обработчик хочет по-разному реагировать на разные правила: например, показать подсказку для `NotEmpty` и отдельное сообщение для `RegExp`.

Помните, что технические детали лучше оставлять в коде ошибки, а пользователю показывать понятный текст. Это облегчает локализацию и не раскрывает внутреннюю структуру приложения.

Для атрибутов, наследующих `AbstractPropertyValidationAttribute` или `AbstractClassValidationAttribute`, сообщение задается через свойство `$errorMessage`: абстрактный класс заменяет стандартные ошибки валидаторов одной ошибкой с указанным текстом.

## Границы

- Покрывает: параметр `errorMessage`, `LocalizableMessage`, `phraseSrcFile`, `getFailedValidator()` и `$errorMessage` абстрактных атрибутов.
- Не покрывает: создание валидаторов и список готовых правил.
- Смежное — `@docs/framework/validation/custom-validators.md`; `@docs/advanced/localization/language-files.md`.

## Как выбрать

- Один язык — строка в `errorMessage`; несколько языков — `LocalizableMessage` с `phraseSrcFile`.
- Нужна разная реакция на правила — проверить `getFailedValidator()`; общий текст — достаточно `errorMessage`.

## Параметры

- `errorMessage: 'Invalid ID!'` — строка сообщения.
- `new LocalizableMessage('MY_MODULE_INVALID_ID', phraseSrcFile: __FILE__)` — локализуемое сообщение.
- `phraseSrcFile` — файл, которому принадлежит языковая фраза.
- `getFailedValidator()` — получить сработавший валидатор.
- `$errorMessage` — общее сообщение для абстрактного атрибута.

## Пример

```php
public function __construct(
    #[PositiveNumber(errorMessage: new LocalizableMessage(
        'MY_MODULE_INVALID_ID',
        phraseSrcFile: __FILE__
    ))]
    public readonly int $id
)
{}
```

```php
$errors = $service->validate($dto)->getErrors();
foreach ($errors as $error)
{
    $failedValidator = $error->getFailedValidator();
    // ...
}
```

## Антипаттерны

### ❌ Текст ошибки прямо в коде без локализации
**Почему плохо:** при добавлении языка сообщения остаются на одном языке, а правки нужно вносить в каждом месте.
**Как надо:** использовать `LocalizableMessage` и языковые файлы.

### ❌ Технические подробности в сообщении пользователю
**Почему плохо:** сообщение раскрывает внутренние имена полей и структуру данных, а также плохо переводится.
**Как надо:** показывать понятный текст, а детали передавать в коде ошибки.

## Чек-лист

- [ ] Сообщение переводится через `LocalizableMessage`, если проект многоязычный?
- [ ] Языковой файл лежит в `lang/<код языка>` с сохранением относительного пути?
- [ ] В сообщении нет технических деталей и внутренних имен полей?
- [ ] Для абстрактного атрибута задан `$errorMessage`?

## Связанные разделы

- @docs/framework/validation/custom-validators.md — собственные правила.
- @docs/advanced/localization/language-files.md — языковые файлы.
- @docs/framework/validation/validation-basics.md — основы валидации.
