---
title: "Готовые правила и валидаторы"
description: "Список атрибутов свойств и классов Bitrix, а также валидаторов: Email, Length, Range, RegExp, NotEmpty, PhoneOrEmail, Json и другие."
ai_summary: "Атрибуты свойств: ElementsType, Email, InArray, Length, Max, Min, NotEmpty, Phone, PhoneOrEmail, PositiveNumber, Range, RegExp, Url, Json. Атрибуты классов: AtLeastOnePropertyNotEmpty и OnlyOneOfPropertyRequired. Валидаторы можно применять без атрибутов."
tags: [bitrix, validation, rules, validators, reference]
---

# Готовые правила и валидаторы

## Описание

Bitrix Framework предоставляет готовые атрибуты и валидаторы для самых частых сценариев проверки данных.

Атрибуты свойств:

- `ElementsType` — проверка типа элементов массива;
- `Email` — валидация email с отключением предварительной обработки адреса через параметр `strict` и проверкой домена через параметр `domainCheck`;
- `InArray` — значение входит в массив допустимых значений;
- `Length` — проверка длины строки;
- `Max` — максимальное значение;
- `Min` — минимальное значение;
- `NotEmpty` — проверка непустого значения с разрешением нуля через параметр `allowZero` и строки из пробелов через параметр `allowSpaces`;
- `Phone` — валидация телефона;
- `PhoneOrEmail` — телефон или email;
- `PositiveNumber` — положительное число;
- `Range` — значение в диапазоне;
- `RegExp` — проверка по регулярному выражению с параметрами `flags` и `offset`, которые передаются в `preg_match()`;
- `Url` — валидный URL;
- `Json` — валидный JSON.

Атрибуты классов: `AtLeastOnePropertyNotEmpty` — хотя бы одно свойство не пусто; `OnlyOneOfPropertyRequired` — ровно одно из перечисленных свойств не пусто.

Валидаторы: `EmailValidator`, `InArrayValidator`, `LengthValidator`, `MaxValidator`, `MinValidator`, `NotEmptyValidator`, `PhoneValidator`, `RegExpValidator`, `UrlValidator`, `JsonValidator`.

Валидаторы без атрибутов применяйте для разовой проверки данных, когда нет необходимости описывать правила в объекте. Такой вариант подходит для существующего кода с массивами и нетипизированными переменными.

## Границы

- Покрывает: готовые атрибуты свойств и классов, валидаторы без атрибутов, параметры `Email`, `NotEmpty`, `RegExp`, `Range`.
- Не покрывает: создание собственных валидаторов и сообщения об ошибках.
- Смежное — `@docs/framework/validation/custom-validators.md`; `@docs/framework/validation/nested-and-arrays.md`.

## Как выбрать

- Правило описывается в объекте — атрибут; разовая проверка значения — валидатор без атрибута.
- Несколько связанных правил — объединить в одном атрибуте через `getValidators()`; одно правило — отдельный атрибут.

## Параметры

- `#[Email(strict: true, domainCheck: true)]` — параметры проверки email.
- `#[NotEmpty(allowZero: true, allowSpaces: false)]` — параметры непустого значения.
- `#[RegExp($pattern, flags: 0, offset: 0)]` — параметры регулярного выражения.
- `#[Range($min, $max)]` — диапазон значения.
- `new EmailValidator()` — валидатор без атрибута.

## Пример

```php
use Bitrix\Main\Validation\Validator\EmailValidator;
$email = 'bitrix@bitrix.ru';
$validator = new EmailValidator();
$result = $validator->validate($email);
if (!$result->isSuccess())
{
    // ...
}
```

```php
final class UserSettingsDto
{
    public function __construct(
        // Свойство должно быть непустым массивом
        #[NotEmpty]
        // Все элементы массива должны быть целыми числами
        #[ElementsType(Type::Integer)]
        public array $favoriteIds = []
    )
    {}
}
```

## Антипаттерны

### ❌ Собственная регулярка вместо `Email`
**Почему плохо:** самописные шаблоны пропускают невалидные адреса и ломаются на международных доменах.
**Как надо:** использовать `#[Email]` с параметрами `strict` и `domainCheck`.

### ❌ Комбинация нескольких атрибутов без проверки порядка
**Почему плохо:** часть правил не срабатывает, если предыдущее уже вернуло ошибку, и сообщения выглядят неполными.
**Как надо:** группировать связанные правила в одном атрибуте через `AbstractPropertyValidationAttribute::getValidators()`.

## Чек-лист

- [ ] Для email используется `#[Email]`, а не самописная регулярка?
- [ ] Связанные правила объединены в одном атрибуте через `getValidators()`?
- [ ] У `#[NotEmpty]` учтены параметры `allowZero` и `allowSpaces`?
- [ ] Валидатор без атрибута применен только для разовой проверки?

## Связанные разделы

- @docs/framework/validation/custom-validators.md — собственные валидаторы.
- @docs/framework/validation/validation-basics.md — применение сервиса.
- @docs/framework/validation/nested-and-arrays.md — массивы и вложенные объекты.
