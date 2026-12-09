---
title: "Команды: CommandInterface и AbstractCommand"
description: "Bitrix\\Main\\Command: CommandInterface, AbstractCommand, run(), execute(), beforeRun(), afterRun() и порядок этапов жизненного цикла команды."
ai_summary: "Команда оформляет одну прикладную операцию с явными входными данными и результатом. Наследник AbstractCommand реализует execute(): Result, а финальный run() сам вызывает validate(), beforeRun(), execute() и afterRun(). beforeRun() возвращает null для продолжения и любой Result для остановки."
tags: [bitrix, d7, command, application-layer, lifecycle, result]
---

# Команды: CommandInterface и AbstractCommand

## Описание

Команда оформляет одну прикладную операцию: входные данные, результат и явный контракт вызова. В Bitrix Framework за это отвечают `Bitrix\Main\Command\CommandInterface` и `Bitrix\Main\Command\AbstractCommand` из `main/lib/Command/`.

`CommandInterface` задает единственный метод `run(): Result`. Никакой регистрации, очереди или command bus интерфейс не подразумевает: это не CLI-команды из `Bitrix\Main\Cli\Command` и не фоновые агенты.

`AbstractCommand` дает штатный жизненный цикл. Наследник реализует `protected function execute(): Result`, а вызывающий код работает только с `run()`.

## Границы

- Покрывает: `CommandInterface`, `AbstractCommand`, `run()`, `execute()`, `beforeRun()`, `afterRun()` и порядок их вызова.
- Не покрывает: валидацию атрибутами, контракт ошибок и `Result`, CLI-команды консоли, HTTP-адаптацию.
- Валидация — `@docs/framework/commands/validation-and-errors.md`; `Result` — `@docs/framework/results-and-errors/result-class.md`; контроллеры — `@docs/framework/controllers/controller-basics.md`.

## Как выбрать

- Операция имеет собственные входные данные и результат, ее вызывают из контроллера, агента и CLI — команда на `AbstractCommand`.
- Нужен только набор вспомогательных методов внутри сервиса — команда не нужна, это сервис.
- Операция состоит из нескольких шагов с откатом — команда плюс явная транзакция внутри `execute()`.
- Нужна консольная точка входа — это `Bitrix\Main\Cli\Command`, а не `CommandInterface`.

## Параметры

- `run(): Result` — публичная точка входа, `final`: запускает валидацию, `beforeRun()`, `execute()`, `afterRun()`.
- `execute(): Result` — прикладная операция, которую реализует наследник.
- `beforeRun(): ?Result` — `null` продолжает выполнение, любой `Result` завершает `run()` вместо `execute()`.
- `afterRun(): void` — хук после нормального возврата `execute()`, в том числе при неуспешном `Result`.

```text
validate()   → неуспех: CommandValidationException, дальше этапы не идут
beforeRun()  → null: execute(); любой Result: немедленный возврат
execute()    → Result: afterRun(); \Exception: CommandException
afterRun()   → run() возвращает результат execute()
```

## Пример

```php
namespace Vendor\Module\Command;

use Bitrix\Main\Command\AbstractCommand;
use Bitrix\Main\Result;
use Bitrix\Main\Validation\Rule\Length;
use Bitrix\Main\Validation\Rule\PositiveNumber;

final class RenameItemCommand extends AbstractCommand
{
    public function __construct(
        #[PositiveNumber]
        public readonly int $id,
        #[Length(min: 1, max: 255)]
        public readonly string $title,
        private readonly ItemWriter $writer,
    )
    {
    }

    protected function execute(): Result
    {
        return $this->writer->rename($this->id, $this->title);
    }
}
```

Вызов и проверка результата:

```php
$result = (new RenameItemCommand($id, $title, $writer))->run();

if (!$result->isSuccess())
{
    // разбор ошибок
}
```

Входные данные передают через конструктор, для неизменяемых значений используют `readonly`-свойства. Атрибуты валидации ставят на свойства, включая promoted-свойства конструктора.

## Антипаттерны

### ❌ Вызов `execute()` напрямую
**Почему плохо:** пропускаются валидация, `beforeRun()` и `afterRun()`, команда ведет себя иначе, чем при штатном запуске.
**Как надо:** вызывать `run()`. Он `final` и сам проводит весь цикл.

### ❌ Повторная ручная валидация перед `run()`
**Почему плохо:** дублирует штатную проверку и расходится с ней при изменении атрибутов.
**Как надо:** объявлять атрибуты на свойствах команды и доверять `validate()`.

### ❌ Неуспешный `Result` без проверки
**Почему плохо:** вызывающий код читает `getData()` у провалившейся операции и получает пустые или частичные данные.
**Как надо:** проверять `isSuccess()` до чтения payload.

### ❌ Ожидание автоматической транзакции
**Почему плохо:** `AbstractCommand` не открывает транзакцию, поэтому несколько записей остаются частично примененными.
**Как надо:** открывать транзакцию явно внутри `execute()` и делать откат и при исключении, и при неуспешном `Result`.

## Исключения и legacy

- Если команда вызывается из Engine Controller, ошибки валидации обрабатывает штатный жизненный цикл контроллера; отдельный `try/catch` вокруг `run()` там не нужен.
- Для гарантированной очистки ресурсов используйте `finally` вокруг операции, а не `afterRun()`: `afterRun()` не вызывается при исключении.

## Чек-лист

- [ ] Команда описывает одну прикладную операцию, а не набор вспомогательных методов?
- [ ] Входные данные передаются через конструктор и типизированы?
- [ ] Вызывающий код использует `run()`, а не `execute()`?
- [ ] Результат проверяется через `isSuccess()` до чтения данных?
- [ ] Транзакция, если она нужна, открыта внутри `execute()` и закрывается на обоих путях?
- [ ] `afterRun()` не используется как замена `finally`?

## Связанные разделы

- @docs/framework/commands/validation-and-errors.md — валидация команды и контракт ошибок.
- @docs/framework/results-and-errors/result-class.md — `Bitrix\Main\Result`.
- @docs/framework/validation/validation-basics.md — атрибуты валидации.
- @docs/framework/controllers/controller-basics.md — вызов команды из контроллера.
- @docs/framework/console-commands/custom-commands.md — консольные команды.
