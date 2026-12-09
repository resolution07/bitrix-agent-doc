---
title: "Вложенные объекты и массивы"
description: "Валидация вложенных объектов через Validatable, проверка типов элементов массива атрибутом ElementsType, DTO для элементов и правило Validatable(iterable)."
ai_summary: "Атрибут Validatable запускает проверку вложенного объекта, путь ошибки включает имена свойств. ElementsType проверяет тип элементов массива по перечислению Type. Для нескольких правил на элемент создают DTO и добавляют Validatable(iterable: true)."
tags: [bitrix, validation, validatable, elementstype, arrays, dto]
---

# Вложенные объекты и массивы

## Описание

Для вложенных объектов используйте атрибут `#[Validatable]`. Он запускает валидацию объекта, на который ссылается свойство, а путь ошибки включает цепочку свойств: например, `order.payment.status`. Это позволяет показать пользователю точное место проблемы.

Атрибут `#[ElementsType]` проверяет, что все элементы массива соответствуют одному из типов перечисления `\Bitrix\Main\Validation\Rule\Enum\Type`: `Type::Integer` — целое число, `Type::String` — строка, `Type::Float` — число с плавающей точкой, `Type::Numeric` — число или строка с числом, для которой `is_numeric()` возвращает `true`.

Атрибут `#[ElementsType]` не проверяет, заполнен ли массив. Для этого дополнительно используйте `#[NotEmpty]`.

Если элементы требуют нескольких правил, создайте для элемента отдельный объект передачи данных (DTO). Атрибут `#[ElementsType]` проверит класс каждого элемента, а `#[Validatable(iterable: true)]` запустит валидацию вложенных объектов. Путь к ошибке будет включать индекс элемента, например `tags.2.name`.

Массив с разнородными параметрами не задает тип каждого значения. Измените структуру объекта: преобразуйте массив в свойства объекта (если это пары `ключ => значение`) или вынесите массив в отдельный объект и добавьте его типизированным свойством.

## Границы

- Покрывает: `#[Validatable]`, `#[Validatable(iterable: true)]`, `#[ElementsType]`, `Type`, DTO для элементов массива.
- Не покрывает: базовое применение `ValidationService` и список готовых правил.
- Смежное — `@docs/framework/validation/validation-basics.md`; `@docs/framework/controllers/request-dto.md`.

## Как выбрать

- Один вложенный объект — `#[Validatable]`; массив объектов — `#[Validatable(iterable: true)]`.
- Элементы одного простого типа — `ElementsType(Type::...)`; элементы с несколькими правилами — DTO и `ElementsType(className:)`.

## Параметры

- `#[Validatable]` — проверить вложенный объект.
- `#[Validatable(iterable: true)]` — проверить объекты в массиве.
- `#[ElementsType(Type::Integer)]` — тип элементов массива.
- `#[ElementsType(className: TagDto::class)]` — класс элементов массива.
- `#[NotEmpty]` — дополнительная проверка непустого массива.

## Пример

```php
final class TagDto
{
    public function __construct(
        #[RegExp('/^[a-z0-9\-_]+$/')]
        #[Length(max: 20)]
        public string $name
    )
    {}
}

final class ArticleDto
{
    public function __construct(
        #[ElementsType(className: TagDto::class)]
        #[Validatable(iterable: true)]
        public array $tags = []
    )
    {}
}
```

## Антипаттерны

### ❌ `ElementsType` без `NotEmpty`
**Почему плохо:** пустой массив проходит проверку типов, поэтому обязательность поля не контролируется.
**Как надо:** добавлять `#[NotEmpty]` вместе с `#[ElementsType]`.

### ❌ Массив разнородных значений в одном свойстве
**Почему плохо:** тип каждого значения неизвестен, валидаторы не могут проверить структуру.
**Как надо:** выносить элементы в DTO или описывать параметры отдельными типизированными свойствами.

## Чек-лист

- [ ] Вместе с `#[ElementsType]` добавлен `#[NotEmpty]`, если массив обязателен?
- [ ] Для массива объектов указан `className` в `ElementsType`?
- [ ] Для валидации элементов добавлен `Validatable(iterable: true)`?
- [ ] Разнородный массив заменен DTO или типизированными свойствами?

## Связанные разделы

- @docs/framework/validation/validation-basics.md — основы валидации.
- @docs/framework/controllers/request-dto.md — DTO реквеста.
- @docs/framework/validation/validation-rules.md — список правил.
