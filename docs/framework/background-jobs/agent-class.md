---
title: "Класс агента в модуле"
description: "Структура сгенерированного класса агента: методы run и runInternal, возврат строки следующего вызова, регистрация непериодического агента с интервалом."
ai_summary: "Команда make:agent создает final-класс с run() и runInternal(). run() вызывает runInternal(), возвращает null при false и строку __METHOD__ . '();' при успехе. Регистрация выполняется через CAgent::AddAgent() с полным именем класса."
tags: [bitrix, agents, make-agent, console, modules]
---

# Класс агента в модуле

## Описание

Генератор `make:agent` создает класс агента в установленном модуле. Команда выполняется из папки `/bitrix/` сайта:

```bash prompt="$"
$ php bitrix.php make:agent UpdateRating -m my.module -n
```

Команда создаст файл `lib/Infrastructure/Agent/UpdateRatingAgent.php` в папке модуля. Опция `-m` задает идентификатор модуля, а `-n` отключает интерактивные вопросы. Генератор добавляет суффикс `Agent` к имени класса и выводит PHP-код регистрации.

Поместите код задачи в метод `runInternal()`. Он возвращает `true`, чтобы продолжить запуски, или `false`, чтобы остановить агента. Метод `run()` оборачивает результат: при `false` возвращает `null`, иначе — строку с полным именем метода, чтобы система вызвала агент снова.

Класс объявлен как `final`, а метод `run()` — статический: система вызывает агент по строке вида `\My\Module\Infrastructure\Agent\UpdateRatingAgent::run();`. Внутри `run()` создается экземпляр `new static()`, поэтому состояние между запусками не сохраняется — все нужные данные агент должен получать из базы или параметров.

Зарегистрируйте агент один раз, например при установке модуля. Следующий пример задает непериодический запуск с интервалом в один час. Система подключает указанный модуль перед вызовом агента, класс загружает автозагрузчик модуля.

## Границы

- Покрывает: класс агента из `make:agent`, методы `run()` и `runInternal()`, возврат строки следующего вызова и регистрацию через `CAgent::AddAgent()`.
- Не покрывает: функции агентов, параметры `AddAgent()` и перевод запуска на cron.
- Смежное — `@docs/framework/background-jobs/agent-registration.md` — параметры регистрации; `@docs/framework/console-commands/make-commands.md` — генератор `make:agent`.

## Как выбрать

- Если код агента живет в модуле — класс в `lib/Infrastructure/Agent/`, созданный через `make:agent`.
- Если модуля нет и сценарий разовый — функция агента, но новый код оформляют классом.

## Параметры

- `run(): ?string` — точка входа агента, возвращает строку следующего вызова или `null`.
- `runInternal(): bool` — код задачи; `true` продолжает запуски, `false` останавливает агента.
- `CAgent::AddAgent($class, $module, $period, $interval)` — регистрация агента.

## Пример

```php
namespace My\Module\Infrastructure\Agent;

final class UpdateRatingAgent
{
    public static function run(): ?string
    {
        $instance = new static();
        $result = $instance->runInternal();

        if ($result === false)
        {
            return null;
        }

        return __METHOD__ . '();';
    }

    private function runInternal(): bool
    {
        // Добавьте код обновления рейтинга

        return true;
    }
}
```

```php
CAgent::AddAgent(
    '\\My\\Module\\Infrastructure\\Agent\\UpdateRatingAgent::run();',
    'my.module',
    'N',
    3600
);
```

## Антипаттерны

### ❌ Хранение состояния в свойствах класса агента
**Почему плохо:** каждый запуск создает новый экземпляр `new static()`, поэтому свойства не переживают предыдущий вызов.
**Как надо:** сохранять состояние в базе или передавать его через строку вызова агента.

### ❌ Возврат `false` из `run()` вместо `null`
**Почему плохо:** `run()` объявлен как `?string`, возврат `false` нарушит типизацию.
**Как надо:** возвращать `null` для остановки и строку вызова для продолжения — это уже делает сгенерированный `run()`.

## Чек-лист

- [ ] Класс объявлен `final`, а `run()` — статическим и возвращает `?string`?
- [ ] Код задачи находится в `runInternal()`, а не в `run()`?
- [ ] `runInternal()` возвращает `true` для продолжения и `false` для остановки?
- [ ] Агент не хранит состояние в свойствах класса?
- [ ] Регистрация выполняется один раз при установке модуля, а не на каждом хите?

## Связанные разделы

- @docs/modules/architecture/module-agents.md — классовые агенты модуля.
- @docs/framework/background-jobs/agent-registration.md — параметры `CAgent::AddAgent`.
- @docs/framework/autoloading/module-classes.md — размещение классов в модуле.
- @docs/framework/console-commands/make-commands.md — генераторы кода.
