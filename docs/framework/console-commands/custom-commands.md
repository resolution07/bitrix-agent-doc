---
title: "Создание собственной консольной команды"
description: "Как создать команду на Symfony Console, зарегистрировать ее в .settings.php модуля, где разместить файлы и как формируется имя команды."
ai_summary: "Команда — класс-наследник Symfony\\Component\\Console\\Command\\Command. Регистрируется в секции console файла .settings.php модуля. Файлы размещают в lib/Cli/Command/. Имя команды формируется из пространства имен: feature:rebuild для RebuildCommand."
tags: [bitrix, console, symfony, cli, modules, settings]
---

# Создание собственной консольной команды

## Описание

Консольная команда в Bitrix Framework — это PHP-класс, который наследуется от `Symfony\Component\Console\Command\Command`. Подробную информацию о создании команд, их структуре и возможностях смотрите в официальной документации Symfony.

После создания класса зарегистрируйте команду в файле `.settings.php` в корне вашего модуля. Если файла нет, создайте его. Если файл уже существует, дополните его, сохранив остальные настройки.

Секция `console` содержит список `commands` с полными именами классов. После добавления команда появится в выводе `php bitrix.php list`.

Размещайте файлы команд в папке `lib/Cli/Command/` внутри модуля. Имя команды формируется на основе пространства имен. Для класса `RebuildCommand` в подпространстве `Feature` имя будет `feature:rebuild`.

Регистрация через `.settings.php` модуля означает, что команда доступна после подключения модуля. Если модуль отключен, команда исчезает из списка — это ожидаемое поведение, а не ошибка.

## Границы

- Покрывает: класс команды — наследник `Command` из Symfony Console, регистрацию в секции `console` файла `.settings.php` модуля и размещение в `lib/Cli/Command/`.
- Не покрывает: запуск команд и встроенные служебные команды.
- Смежное — `@docs/framework/console-commands/running-commands.md` — запуск и справка; `@docs/framework/settings/settings-file.md` — `.settings.php`.

## Параметры

- `console` — секция настроек модуля.
- `console.value.commands` — массив полных имен классов команд.
- `console.readonly` — защита секции от изменения через API.

## Пример

```php

return [
    'console' => [
        'value' => [
            'commands' => [
                // Регистрация команды
                \Partner\Module\Cli\Command\Feature\RebuildCommand::class,
            ],
        ],
        'readonly' => true,
    ],
];
```

```text
/local/modules/partner.module/
├── .settings.php          # Регистрация команд
├── install/
│   └── index.php
└── lib/
    └── Cli/
        └── Command/
            └── Feature/
                └── RebuildCommand.php
```

## Антипаттерны

### ❌ Размещение команд вне `lib/Cli/Command/`
**Почему плохо:** нарушается соглашение модуля, из которого формируется имя команды, и код сложнее найти.
**Как надо:** размещать команды в `lib/Cli/Command/` с подпапками по пространствам имен.

### ❌ Регистрация команды в глобальном `.settings.php`
**Почему плохо:** команда перестает быть частью модуля, ее нельзя отключить вместе с модулем и легко потерять при переносе.
**Как надо:** регистрировать команду в `.settings.php` своего модуля в секции `console`.

## Чек-лист

- [ ] Класс команды наследует базовый класс Symfony Console `Command`?
- [ ] Команда зарегистрирована в секции `console.value.commands` файла `.settings.php` своего модуля?
- [ ] Файл команды лежит в `lib/Cli/Command/` с подпапками по namespace?
- [ ] Имя команды соответствует namespace, например `feature:rebuild`?
- [ ] Команда не регистрируется в глобальном `.settings.php`?

## Связанные разделы

- @docs/framework/console-commands/running-commands.md — запуск и справка.
- @docs/framework/settings/settings-file.md — структура `.settings.php`.
- @docs/framework/autoloading/module-classes.md — размещение классов модуля.
