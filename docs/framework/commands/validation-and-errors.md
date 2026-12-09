---
title: "Валидация команды и ошибки выполнения"
description: "validate(), CommandValidationException и getValidationErrors(), CommandException и getPrevious(), различие ошибок валидации и прикладного Result."
ai_summary: "Команда валидирует себя сама через validate() и атрибуты на свойствах. Неуспех дает CommandValidationException с getValidationErrors(), а \\Exception из execute() оборачивается в CommandException с исходной причиной в getPrevious(). PHP \\Error и исключения хуков не оборачиваются."
tags: [bitrix, d7, command, validation, errors, exception]
---

# Валидация команды и ошибки выполнения

## Описание

У команды два разных канала отказов, и их нельзя смешивать:

- непрошедшая валидация входных данных — исключение `CommandValidationException` с коллекцией ошибок;
- прикладной отказ операции — неуспешный `Bitrix\Main\Result`, который возвращает `execute()`.

Третий случай — непойманное `\Exception` из `execute()`: framework оборачивает его в `CommandException` и сохраняет исходную причину.

## Границы

- Покрывает: `validate()`, `CommandValidationException`, `getValidationErrors()`, `CommandException`, `getPrevious()`, различие каналов ошибок.
- Не покрывает: сам жизненный цикл команды, устройство `Result` и `ErrorCollection`, валидацию в контроллере.
- Жизненный цикл — `@docs/framework/commands/overview.md`; `Result` — `@docs/framework/results-and-errors/result-class.md`; ошибки — `@docs/framework/results-and-errors/error-collection.md`.

## Как выбрать

- Данные не соответствуют контракту (пустое поле, неверный формат) — атрибуты валидации, `CommandValidationException`.
- Операция корректно завершилась отказом по бизнес-правилу — неуспешный `Result`.
- Сломалось окружение (нет соединения, недоступен внешний сервис) — `\Exception`, которая станет `CommandException`.
- Нужна дополнительная проверка помимо атрибутов — переопределить `validate()` и вернуть `ValidationResult`.

## Параметры

- `validate(): ValidationResult` — стандартная проверка объекта через `main.validation.service`.
- `CommandValidationException::getValidationErrors()` — коллекция ошибок валидации.
- `CommandException::getPrevious()` — исходное исключение из `execute()`.
- `CommandException::$command` — публичное свойство с объектом команды.

## Пример

```php
use Bitrix\Main\Command\AbstractCommand;
use Bitrix\Main\Result;
use Bitrix\Main\Validation\Rule\NotEmpty;

final class ImportCommand extends AbstractCommand
{
    public function __construct(
        #[NotEmpty]
        public readonly string $source,
        private readonly ItemImporter $importer,
    )
    {
    }

    protected function execute(): Result
    {
        return $this->importer->run($this->source);
    }
}
```

Если нужна проверка сверх атрибутов, `validate()` переопределяют, вызывая `parent::validate()` и добавляя ошибки к его результату `ValidationResult`. Штатная проверка при этом сохраняется.

## Антипаттерны

### ❌ Переопределение `validate()` без `parent::validate()`
**Почему плохо:** атрибуты на свойствах перестают проверяться, и валидация молча теряет часть контракта.
**Как надо:** вызывать `parent::validate()` и добавлять проверки к его результату.

### ❌ Прикладной отказ через исключение
**Почему плохо:** вызывающий код вынужден ловить исключение там, где ожидается `Result`, и теряется единый контракт.
**Как надо:** возвращать неуспешный `Result` с ошибками, а исключения оставлять для сбоев окружения.

### ❌ Расчет на то, что `CommandException` покроет любой сбой
**Почему плохо:** оборачиваются только `\Exception` из `execute()`; ошибки валидации, хуков и PHP `\Error` проходят мимо.
**Как надо:** обрабатывать `CommandValidationException` отдельно и не строить логику на предположении о единой обертке.

### ❌ Чтение `getData()` при неуспешном `Result`
**Почему плохо:** данные могут быть частичными, и код принимает неполный результат за готовый.
**Как надо:** сначала `isSuccess()`, потом payload.

## Исключения и legacy

- В Engine Controller `CommandValidationException` обрабатывается штатным жизненным циклом и превращается в ответ с ошибками; отдельная обработка нужна только вне контроллера.
- Успешный `Result` без данных тоже считается результатом работы команды и не означает ошибку.

## Чек-лист

- [ ] Ошибки входных данных и прикладной отказ разделены по разным каналам?
- [ ] При переопределении `validate()` вызывается `parent::validate()`?
- [ ] `CommandValidationException` обрабатывается на вызывающей границе?
- [ ] `CommandException` разбирается через `getPrevious()`, а не по тексту сообщения?
- [ ] Код не рассчитывает, что обертка покроет PHP `\Error` и исключения хуков?

## Связанные разделы

- @docs/framework/commands/overview.md — жизненный цикл команды.
- @docs/framework/results-and-errors/result-class.md — `Result` и `isSuccess()`.
- @docs/framework/results-and-errors/error-collection.md — коллекция ошибок.
- @docs/framework/validation/validation-basics.md — атрибуты и `ValidationResult`.
- @docs/framework/validation/validation-in-controllers.md — валидация на уровне контроллера.
