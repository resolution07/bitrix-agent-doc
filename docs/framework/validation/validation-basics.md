---
title: "Валидация: правила и сервис проверки"
description: "Система валидации Bitrix на атрибутах: правила в классе, ValidationService, результат ValidationResult и особенность nullable-свойств."
ai_summary: "Валидация доступна с версии 24.300.0. Правила задают атрибутами над свойствами и классом, проверяют через ValidationService по ключу main.validation.service. validate() возвращает ValidationResult с ошибками всех валидаторов. Неинициализированное nullable-свойство пропускается."
tags: [bitrix, d7, validation, attributes, validationservice]
---

# Валидация: правила и сервис проверки

## Описание

Валидация данных — это проверка информации на соответствие заданным правилам. Например, числовой идентификатор должен быть положительным, а email — соответствовать формату адреса. Система валидации доступна с версии `24.300.0` главного модуля.

В Bitrix Framework данные можно проверять вручную в конструкторе или методах, но ручные проверки приводят к дублированию кода и усложняют поддержку. Система валидации на основе атрибутов позволяет задавать правила в классах, проверять объекты через единый сервис, проверять параметры действий контроллера до вызова действия и централизованно обрабатывать ошибки.

Правило и валидатор выполняют разные задачи. Правило — PHP-атрибут, который связывает свойство, параметр или класс с проверкой. Валидатор реализует интерфейс `ValidatorInterface`, проверяет переданное значение и возвращает `ValidationResult`.

Объект проверяют через `\Bitrix\Main\Validation\ValidationService` по ключу `main.validation.service`. Сервис предоставляет метод `validate()`, который возвращает `ValidationResult`. Результат содержит ошибки всех сработавших валидаторов.

Валидация работает через рефлексию, поэтому модификаторы доступа не влияют на проверку свойств.

Система `Bitrix\Main\Validation` не проверяет данные, которые передают в методы `add()` и `update()` ORM-класса: у полей ORM свой механизм валидаторов. Валидатор из `Bitrix\Main\Validation` можно вызвать внутри callable-валидатора поля ORM.

## Границы

- Покрывает: систему валидации на атрибутах, `ValidationService` по ключу `main.validation.service`, `ValidationResult`, nullable-свойства.
- Не покрывает: готовые правила и валидацию в контроллерах.
- Смежное — `@docs/framework/validation/validation-rules.md`; `@docs/framework/validation/validation-in-controllers.md`.

## Как выбрать

- Правила на свойствах DTO — `Bitrix\Main\Validation`; правила полей ORM — валидаторы ORM или callable-валидатор.
- Правило про одно значение — валидатор свойства; правило про связи свойств — атрибут класса.

## Параметры

- `#[PositiveNumber]`, `#[Email]`, `#[Phone]` — правила свойств.
- `#[AtLeastOnePropertyNotEmpty(['email', 'phone'])]` — правило класса.
- `main.validation.service` — ключ сервиса в Service Locator.
- `validate($object): ValidationResult` — проверка объекта.
- `ValidationResult::isSuccess()` / `getErrors()` — результат.

## Пример

```php
use Bitrix\Main\Validation\Rule\AtLeastOnePropertyNotEmpty;
use Bitrix\Main\Validation\Rule\Email;
use Bitrix\Main\Validation\Rule\Phone;
use Bitrix\Main\Validation\Rule\PositiveNumber;

#[AtLeastOnePropertyNotEmpty(['email', 'phone'])]
final class User
{
    #[PositiveNumber]
    private ?int $id;

    #[Email]
    private ?string $email;

    #[Phone]
    private ?string $phone;

    // getters & setters...
}
```

## Антипаттерны

### ❌ Ручные проверки в конструкторе
**Почему плохо:** код проверок дублируется, ошибки возвращаются по одной, а правила не видны в объявлении класса.
**Как надо:** описывать правила атрибутами и проверять объект через `ValidationService`.

### ❌ Ожидание проверки ORM-полей системой валидации
**Почему плохо:** `add()` и `update()` не вызывают `Bitrix\Main\Validation`, поэтому правила молча не применяются.
**Как надо:** использовать валидаторы ORM-полей или вызывать валидатор внутри callable-валидатора поля.

## Чек-лист

- [ ] Правила описаны атрибутами, а не ручными проверками в конструкторе?
- [ ] Объект проверяется через `ValidationService` по ключу `main.validation.service`?
- [ ] Для полей ORM используется механизм валидаторов ORM, а не `Bitrix\Main\Validation`?
- [ ] Результат проверяется через `isSuccess()` или `getErrors()`?

## Связанные разделы

- @docs/framework/validation/nested-and-arrays.md — вложенные объекты и массивы.
- @docs/framework/validation/validation-in-controllers.md — валидация в контроллерах.
- @docs/framework/validation/validation-rules.md — список готовых правил.
