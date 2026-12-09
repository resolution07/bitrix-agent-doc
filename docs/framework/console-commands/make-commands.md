---
title: "Команды make: генерация кода"
description: "Обзор генераторов bitrix.php make: компонент, контроллер, ORM-класс, агент, сущность, событие, обработчик, сообщение, модуль, реквест и сервис."
ai_summary: "Команды make создают классы и заготовки: make:component, make:controller, make:tablet, make:agent, make:entity, make:event, make:eventhandler, make:message, make:messagehandler, make:module, make:request, make:service. Опции -n, --prefix и --context управляют интерактивностью и структурой."
tags: [bitrix, console, make, generators, scaffolding]
---

# Команды make: генерация кода

## Описание

Команды `make` генерируют код объектов. Большинство из них доступно с версии main 25.900.0.

`make:component` создает компонент с классом и шаблоном. Компонент размещают в модуле, общей папке или локально. Имя компонента указывают в формате `пространство_имен:имя_компонента`, например `my:user.card`. Часть до двоеточия — пространство имен компонента, а не пространство имен PHP. Если опустить пространство имен, команда использует `bitrix`.

`make:controller` генерирует класс-наследник `Bitrix\Main\Engine\Controller`. `make:tablet` создает ORM-класс для таблицы базы данных. `make:agent` создает класс агента и выводит PHP-код регистрации. `make:entity` генерирует класс сущности бизнес-логики. `make:event` создает класс события, `make:eventhandler` — класс обработчика. `make:message` и `make:messagehandler` создают классы для брокера сообщений. `make:module` создает заготовку модуля в `/local/modules/<id>/`. `make:request` генерирует класс Request для валидации параметров, `make:service` — класс сервиса.

Команды `make` интерактивны: чтобы выполнить команду сразу, используйте `-n` и укажите обязательные параметры.

Управлять структурой файлов при генерации кода можно опциями `--prefix` (добавляет префикс к стандартному пространству имен) и `--context` (помещает класс в подпространство).

## Границы

- Покрывает: команды `make:component`, `make:controller`, `make:tablet`, `make:agent`, `make:entity`, `make:event`, `make:message`, `make:module`, `make:request`, `make:service` и опции генерации.
- Не покрывает: собственную консольную команду и структуру созданного компонента.
- Смежное — `@docs/framework/console-commands/custom-commands.md` — своя команда; `@docs/framework/components/component-structure.md` — структура.

## Как выбрать

- Если компонент живет в модуле — `make:component my:user.card --module=my.module`.
- Если компонент общий для проекта — `--no-module --local` и папка `/local/components/`.
- Если нужна вложенность в namespace — `--prefix` или `--context`.
- Если генератор запускается в автоматизации — добавить `-n`.

## Параметры

- `-m <module-id>` — модуль, в котором создается класс.
- `--actions=list,get` — действия контроллера.
- `--fields=title,description` — поля сущности или реквеста.
- `-n` — отключить интерактивные вопросы.
- `--prefix=V2` — префикс пространства имен.
- `--context=FeatureName` — подпространство имен и подкаталог.
- `--name`, `--description`, `--module-version` — параметры `make:module`.

## Пример

```bash prompt="$"
# Создать компонент внутри модуля
$ php bitrix.php make:component my:user.card --module=my.module

# Создать компонент в папке /local/components/my/
$ php bitrix.php make:component my:user.card --no-module --local -n
```

```bash prompt="$"
# Создает класс в папке lib/V2/Infrastructure/Controller/
$ php bitrix.php make:controller MyPost -m my.module --prefix=V2 -n

# Создает класс в папке lib/Infrastructure/Agent/FeatureName/
$ php bitrix.php make:agent MyAgent -m my.module --context=FeatureName -n
```

## Антипаттерны

### ❌ Собственный компонент в `/bitrix/components/bitrix/`
**Почему плохо:** эта папка предназначена для системных компонентов; собственный код в ней перезаписывается при обновлениях и нарушает правила кастомизации.
**Как надо:** использовать пространство имен проекта и папку `/local/components/`, например `make:component my:user.card --no-module --local`.

### ❌ Запуск генератора без `-n` в автоматизации
**Почему плохо:** команда задает интерактивные вопросы и не завершается в скрипте или CI.
**Как надо:** передавать все обязательные параметры и добавлять `-n`.

## Чек-лист

- [ ] Компонент создается в `/local/components/` или модуле, а не в `/bitrix/components/bitrix/`?
- [ ] В автоматизации добавлена опция `-n`?
- [ ] Пространство имен компонента указано до двоеточия в имени?
- [ ] Опции `--prefix` или `--context` применены, если нужна вложенность?
- [ ] Модуль для генерации задан через `-m` или `--module`?

## Связанные разделы

- @docs/framework/console-commands/custom-commands.md — собственная команда.
- @docs/framework/components/component-structure.md — структура компонента.
- @docs/framework/background-jobs/agent-class.md — класс агента.
