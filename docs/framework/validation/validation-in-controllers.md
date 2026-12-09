---
title: "Валидация в контроллерах"
description: "Проверка параметров действия атрибутом, DTO с правилами, фабрика createFromRequest, ValidationParameter и формат ответа при ошибке валидации."
ai_summary: "Правило можно повесить прямо на параметр действия, тогда значение проверяется до вызова. Для набора значений создают DTO с атрибутами и фабрикой createFromRequest, а подключают через ValidationParameter в getAutoWiredParameters(). При ошибке действие не вызывается."
tags: [bitrix, validation, controllers, dto, autowiring, errors]
---

# Валидация в контроллерах

## Описание

В контроллерах система валидации проверяет данные из запроса до их обработки.

Для скалярного значения добавьте правило непосредственно к параметру действия. Механизм привязки аргументов проверяет значение до вызова действия: например, `#[PositiveNumber] int $id` не пропустит отрицательный идентификатор.

Для набора связанных значений создайте DTO с правилами на свойствах. Проверить DTO в действии можно через `ValidationService`: получите сервис в `init()`, вызовите `validate($dto)` и при ошибке передайте `$result->getErrors()` в `addErrors()`, вернув `null`.

Чтобы избежать повторения кода разбора запроса, создайте фабричный метод в DTO — `createFromRequest(HttpRequest $request)`. Класс `Bitrix\Main\Validation\Engine\AutoWire\ValidationParameter` создает DTO через указанную фабрику и проверяет его перед передачей в действие.

При ошибке валидации контроллер не вызывает метод действия и возвращает ошибку в стандартном формате: `data` равно `null`, `status` — `error`, а в `errors` перечислены поля с сообщениями. Код ошибки совпадает с именем свойства DTO, поэтому клиент может подсветить конкретное поле формы.

## Границы

- Покрывает: правило на параметре действия, DTO с `createFromRequest()`, `ValidationParameter` в `getAutoWiredParameters()`, формат ответа при ошибке.
- Не покрывает: DTO реквеста и общий формат ошибок контроллера.
- Смежное — `@docs/framework/controllers/request-dto.md`; `@docs/framework/controllers/errors.md`.

## Как выбрать

- Одно скалярное значение — правило на параметре действия; набор связанных значений — DTO и `ValidationParameter`.
- DTO собирается из запроса вручную — `createFromRequest()` в действии; автоваринг — `ValidationParameter` в `getAutoWiredParameters()`.

## Параметры

- `#[PositiveNumber] int $id` — правило на параметре действия.
- `CreateUserDto::createFromRequest($request)` — фабрика DTO.
- `ValidationParameter($className, $factory)` — автоваринг с валидацией.
- `$this->addErrors($result->getErrors())` — передача ошибок.
- Поле `errors[].code` — имя свойства DTO.

## Пример

```php
public function getAutoWiredParameters()
{
    return [
        new \Bitrix\Main\Validation\Engine\AutoWire\ValidationParameter(
            CreateUserDto::class,
            fn() => CreateUserDto::createFromRequest($this->getRequest()),
        ),
    ];
}

public function createAction(CreateUserDto $dto): array
{
    // create logic ...
    return [];
}
```

```json
{
    "data": null,
    "errors": [
        {
            "code": "password",
            "customData": null,
            "message": "Значение поля не может быть пустым"
        }
    ],
    "status": "error"
}
```

## Антипаттерны

### ❌ Валидация после изменения данных
**Почему плохо:** неверные данные успевают попасть в базу, и откатывать изменения приходится вручную.
**Как надо:** проверять DTO до вызова бизнес-логики, через `ValidationParameter` или `ValidationService`.

### ❌ Ручной разбор запроса в каждом действии
**Почему плохо:** код дублируется, а правила проверки расходятся между действиями.
**Как надо:** описывать фабрику `createFromRequest()` в DTO и подключать DTO через автоваринг.

## Чек-лист

- [ ] Валидация выполняется до вызова бизнес-логики?
- [ ] Для набора значений используется DTO с `createFromRequest()`?
- [ ] DTO подключен через `ValidationParameter` в `getAutoWiredParameters()`?
- [ ] Ошибки передаются в `addErrors()` и действие возвращает `null`?
- [ ] Код ошибки совпадает с именем свойства DTO?

## Связанные разделы

- @docs/framework/controllers/request-dto.md — DTO реквеста.
- @docs/framework/controllers/errors.md — формат ошибок контроллера.
- @docs/framework/validation/validation-basics.md — основы валидации.
