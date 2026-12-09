---
title: "DTO реквеста и валидация в действии"
description: "DTO реквеста описывает входные данные действия: генерация make:request, атрибуты валидации, регистрация через ValidationParameter и фабрика из запроса."
ai_summary: "DTO реквеста применяет валидацию до вызова действия. Класс создается командой make:request, правила задаются атрибутами NotEmpty и Length. Регистрация выполняется через ValidationParameter в getAutoWiredParameters(), фабрика createFromRequest собирает объект из запроса."
tags: [bitrix, controllers, dto, validation, request, autowiring]
---

# DTO реквеста и валидация в действии

## Описание

DTO реквеста описывает входные данные, применяет валидацию и передает подготовленный объект в действие. Для подключения DTO к действию используется автоваринг.

Создайте реквест командой `make:request`. Команда использует AJAX-пространство имен из `.settings.php` и создаст файл в подпапке `Request` рядом с контроллером. Сгенерированное содержимое уже подходит для передачи данных в действие: чтобы добавить валидацию, дополните файл атрибутами `NotEmpty` и `Length`.

DTO — обычный класс с публичными readonly-свойствами в конструкторе. Атрибуты описывают правила проверки, а статический метод `createFromRequest()` собирает объект из запроса. Такой фабричный метод избавляет от повторения кода разбора параметров в каждом действии.

Зарегистрируйте DTO в контроллере через `getAutoWiredParameters()`, вернув объект `ValidationParameter` с классом DTO и замыканием-фабрикой. Валидация выполняется до вызова действия. При ошибках действие не запускается, а контроллер возвращает стандартный JSON-ответ со статусом `error`.

Не смешивайте правила автоваринга разных контроллеров в одном методе: у `Web\Iblock` и `Ajax\Iblock` должны быть свои `getAutoWiredParameters()`.

## Границы

- Покрывает: DTO реквеста, команду `make:request`, атрибуты `NotEmpty` и `Length`, `createFromRequest()`, регистрацию через `ValidationParameter`.
- Не покрывает: встроенные аргументы действия и общую систему валидации.
- Смежное — `@docs/framework/controllers/request-parameters.md`, `@docs/framework/validation/validation-basics.md`.

## Как выбрать

- Одни правила нужны нескольким действиям — DTO с атрибутами и `ValidationParameter`.
- Проверка нужна до вызова действия — валидация в DTO, а не в теле действия.
- Поля запроса приходят под разными ключами — собирайте объект в `createFromRequest()`.

## Параметры

- `#[NotEmpty]` — значение обязательно и не пустое.
- `#[Length(max: 10000)]` — ограничение длины строки.
- `ValidationParameter($className, $factory)` — правило автоваринга с валидацией.
- `createFromRequest(\Bitrix\Main\Request $request): self` — фабрика DTO.

## Пример

```php
final class IblockCreateRequest
{
    public function __construct(
        #[NotEmpty]
        public readonly ?string $name,
        #[NotEmpty]
        public readonly ?string $type,
        #[Length(max: 10000)]
        public readonly ?string $description,
    )
    {
    }

    public static function createFromRequest(\Bitrix\Main\Request $request): self
    {
        return new self(
            $request->get('name'),
            $request->get('type'),
            $request->get('description'),
        );
    }
}
```

```php
public function getAutoWiredParameters(): array
{
    return [
        new \Bitrix\Main\Validation\Engine\AutoWire\ValidationParameter(
            IblockCreateRequest::class,
            fn () => IblockCreateRequest::createFromRequest($this->getRequest()),
        ),
    ];
}
```

## Антипаттерны

### ❌ Ручная проверка полей в начале действия
```php
// ПЛОХО
if (empty($request->get('name'))) { $this->addError(...); return null; }
```
**Почему плохо:** проверки дублируются в каждом действии, легко пропустить поле и вернуть неполный набор ошибок.
**Как надо:** описывать правила атрибутами в DTO и подключать его через `ValidationParameter`.

### ❌ DTO без фабрики и ручное заполнение свойств
**Почему плохо:** разбор запроса повторяется в действиях, а DTO перестает быть единой точкой описания входных данных.
**Как надо:** добавлять статический `createFromRequest()` и использовать его в автоваринге.

## Чек-лист

- [ ] DTO зарегистрирован через `ValidationParameter` в `getAutoWiredParameters()` этого контроллера?
- [ ] Правила заданы атрибутами `NotEmpty` и `Length`, а не ручными проверками?
- [ ] Фабрика `createFromRequest()` заполняет все свойства DTO?
- [ ] При ошибке валидации действие не запускается?
- [ ] Правила `Web`- и `Ajax`-контроллеров не смешаны в одном методе?

## Связанные разделы

- @docs/framework/controllers/request-parameters.md — связывание аргументов действия.
- @docs/framework/validation/validation-basics.md — система валидации.
- @docs/framework/controllers/autowiring.md — правила автоваринга.
