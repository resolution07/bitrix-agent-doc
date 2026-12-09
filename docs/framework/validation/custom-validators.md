---
title: "Собственные валидаторы и атрибуты"
description: "Создание валидатора на ValidatorInterface, атрибутов свойств и классов, объединение валидаторов через AbstractPropertyValidationAttribute и errorMessage."
ai_summary: "Валидатор реализует ValidatorInterface с validate(mixed): ValidationResult. Атрибуты свойств реализуют PropertyValidationAttributeInterface с validateProperty(), атрибуты классов — ClassValidationAttributeInterface с validateObject(). Наследники Abstract* задают errorMessage для своих правил."
tags: [bitrix, validation, custom-validators, attributes, interfaces]
---

# Собственные валидаторы и атрибуты

## Описание

Каждый валидатор реализует интерфейс `\Bitrix\Main\Validation\Validator\ValidatorInterface` с методом `public function validate(mixed $value): ValidationResult`. Валидатор проверяет значение, не определяет, относится ли значение к свойству или классу, и не зависит от атрибутов.

Пример `MinValueValidator`: класс реализует интерфейс, конструктор принимает минимальное значение, метод `validate()` создает `ValidationResult`, проверяет тип и минимальное значение, добавляет найденные ошибки и возвращает результат. В `ValidationError` передается `failedValidator: $this`, чтобы потом можно было получить сработавший валидатор.

Атрибуты свойств реализуют `PropertyValidationAttributeInterface` и используют метод `validateProperty(mixed $propertyValue): ValidationResult`. Если для проверки нужно несколько валидаторов, используйте абстрактный класс `AbstractPropertyValidationAttribute` и реализуйте `getValidators(): array`, вернув список валидаторов.

Атрибуты класса реализуют `ClassValidationAttributeInterface` и используют метод `validateObject(object $object): ValidationResult`. Они подходят для проверки связей между свойствами: например, что в классе не больше двух свойств.

Если атрибут наследуется от `AbstractClassValidationAttribute` или `AbstractPropertyValidationAttribute`, задайте сообщение об ошибке через свойство `$errorMessage`. Абстрактный класс заменяет стандартные ошибки валидаторов одной ошибкой с указанным текстом.

## Границы

- Покрывает: `ValidatorInterface`, `PropertyValidationAttributeInterface`, `ClassValidationAttributeInterface`, `AbstractPropertyValidationAttribute`, `$errorMessage`.
- Не покрывает: готовые правила и текст сообщений об ошибках.
- Смежное — `@docs/framework/validation/validation-rules.md`; `@docs/framework/validation/messages.md`.

## Как выбрать

- Проверка одного значения — `ValidatorInterface`; проверка свойства — атрибут свойства; связей в объекте — атрибут класса.
- Несколько валидаторов на свойство — `AbstractPropertyValidationAttribute::getValidators()`; один — прямой атрибут.

## Параметры

- `ValidatorInterface::validate(mixed $value): ValidationResult` — валидатор.
- `PropertyValidationAttributeInterface::validateProperty(mixed $value)` — атрибут свойства.
- `AbstractPropertyValidationAttribute::getValidators(): array` — набор валидаторов.
- `ClassValidationAttributeInterface::validateObject(object $object)` — атрибут класса.
- `$errorMessage` — общее сообщение атрибута.

## Пример

```php
final class MinValueValidator implements ValidatorInterface
{
    public function __construct(
        private readonly int $min
    )
    {}

    public function validate(mixed $value): ValidationResult
    {
        $result = new ValidationResult();
        if (!is_numeric($value))
        {
            $result->addError(
                new ValidationError(
                    'Значение должно быть числом',
                    failedValidator: $this
                )
            );
            return $result;
        }
        if ($value < $this->min)
        {
            $result->addError(
                new ValidationError(
                    'Значение меньше допустимого минимума',
                    failedValidator: $this
                )
            );
        }
        return $result;
    }
}
```

```php
#[Attribute(Attribute::TARGET_PROPERTY)]
final class Range extends AbstractPropertyValidationAttribute
{
    public function __construct(
        private readonly int $min,
        private readonly int $max,
        protected string|LocalizableMessageInterface|null $errorMessage = null
    )
    {}

    protected function getValidators(): array
    {
        return [
            new MinValidator($this->min),
            new MaxValidator($this->max),
        ];
    }
}
```

## Антипаттерны

### ❌ Валидатор, который знает про свойство или контроллер
**Почему плохо:** такой валидатор нельзя переиспользовать, а его поведение зависит от контекста вызова.
**Как надо:** проверять только переданное значение и возвращать `ValidationResult`.

### ❌ Новый атрибут для каждого текста ошибки
**Почему плохо:** классы дублируются, а правила расходятся между собой.
**Как надо:** использовать параметр `errorMessage` или `LocalizableMessage` в одном атрибуте.

## Чек-лист

- [ ] Валидатор проверяет только переданное значение и не знает о свойстве или контроллере?
- [ ] В `ValidationError` передан `failedValidator`?
- [ ] Несколько валидаторов объединены через `getValidators()`?
- [ ] Текст ошибки задан через `errorMessage`, а не отдельным атрибутом на каждый случай?

## Связанные разделы

- @docs/framework/validation/validation-rules.md — готовые правила.
- @docs/framework/validation/messages.md — сообщения об ошибках и локализация.
- @docs/framework/validation/validation-basics.md — применение сервиса.
