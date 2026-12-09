---
title: "Соглашения по проектированию модуля Bitrix"
description: "Единые правила модуля: идентификатор и namespace, структура, автозагрузка без include.php, .settings.php, Config, установка сущностей и агентов, установка файлов через CopyDirFiles."
ai_summary: "Собственный модуль имеет идентификатор vendor.module и namespace Vendor\\Module. Классы лежат в lib/ и загружаются автоматически: include.php и ручной require не нужны. .settings.php хранит сервисы и статические настройки, lib/Config.php читает параметры, options.php и default_option.php отвечают за пользовательские настройки. Установка разделена на отдельные методы, таблицы создаются только при отсутствии, удаление при наличии сущностей двухшаговое с вопросом об ORM-таблицах."
tags: [bitrix, modules, conventions, namespace, autoload, settings, install, agents]
---

# Соглашения по проектированию модуля Bitrix

## Описание

Правила ниже задают единый способ создания пользовательских модулей в `/local/modules/`. За основу взяты модули `vendor.currency` и `vendor.redirect`, а также раздельная установка сущностей, событий, агентов и шаблонов из модулей `vendor.*`.

Правила не регламентируют внутреннюю архитектуру `lib/`. Исключения — `lib/Config.php` и `lib/Agent/*`.

## Границы

- Покрывает: единые правила модуля — идентификатор и namespace, структура, автозагрузка, `.settings.php`, `Config`, раздельная установка, агенты.
- Не покрывает: внутреннюю архитектуру `lib/` и полный жизненный цикл установки.
- Настройки модуля — `@docs/modules/architecture/module-settings.md`; жизненный цикл — `@docs/modules/architecture/module-install-lifecycle.md`.

## Как выбрать

- Настройка статическая — `.settings.php`; пользовательская — `Option`, `options.php` и `default_option.php`.
- Установка использует классы из `lib/` — регистрировать модуль до `InstallDB`.

## 1. Идентификатор и пространство имен

Собственный модуль именуют `vendor.module` и размещают в `/local/modules/vendor.module/`.

| Модуль | Namespace | Папка классов |
|---|---|---|
| `vendor.currency` | `Vendor\Currency` | `lib/` |
| `vendor.redirect` | `Vendor\Redirect` | `lib/` |
| `vendor.order.changelog` | `Vendor\Order\Changelog` | `lib/` |

Идентификатор без точки ядро относит к ядру Bitrix и строит namespace `Bitrix\<Name>`. Для собственного кода используйте идентификатор с точкой.

Класс установщика — идентификатор модуля с точкой, замененной на подчеркивание:

```text
vendor.currency → vendor_currency
vendor.module   → vendor_module
```

## 2. Структура модуля

```text
/local/modules/vendor.module/
├── admin/
│   ├── menu.php
│   └── module_page.php
├── install/
│   ├── admin/
│   ├── themes/
│   ├── components/
│   ├── index.php
│   ├── version.php
│   ├── step.php
│   ├── unstep1.php
│   └── unstep2.php
├── lang/
│   └── ru/
│       ├── install/
│       ├── admin/
│       └── options.php
├── lib/
│   ├── Config.php
│   └── Agent/
│       └── RateAgent.php
├── .settings.php
├── default_option.php
├── options.php
└── prolog.php
```

`include.php` для классов не создают. Он нужен только для процедурного API, констант или особых случаев, которые нельзя оформить классом.

## 3. Автозагрузка

`Loader::includeModule('vendor.module')` регистрирует PSR-4-корень `lib/` для namespace `Vendor\Module`.

```text
lib/Config.php              → Vendor\Module\Config
lib/Service/SyncService.php → Vendor\Module\Service\SyncService
lib/Agent/RateAgent.php     → Vendor\Module\Agent\RateAgent
```

Правила:

- один класс — один файл;
- имя файла совпадает с именем класса;
- регистр папок и файлов совпадает с namespace;
- `lib` не входит в namespace;
- перед использованием классов модуль подключают через `Loader::includeModule()`;
- вручную классы не подключают;
- `lib/autoload.php` автоматически не подключается.

### ❌ `include.php` для классов

**Почему плохо:** namespace уже регистрируется загрузчиком, а ручная карта классов дублирует автозагрузку и ломается при переносе файлов.

**Как надо:** соблюдать namespace и подключать только модуль.

### ❌ Ручной `require` класса из `lib/`

**Почему плохо:** обходит PSR-4, ломает кеш опкодов и не работает для классов из `/local/modules/`.

**Как надо:** `Loader::includeModule('vendor.module')` и обращение по FQCN.

## 4. Настройки и конфигурация

- `.settings.php` — сервисы и статические настройки, которые не меняются через `options.php`.
- `lib/Config.php` — единая точка чтения параметров через `Option` и `Configuration`.
- `default_option.php` — значения по умолчанию для `Option`.
- `options.php` — пользовательские настройки, права и валидация.

Подробно — в статье `@docs/modules/architecture/module-settings.md`.

## 5. Установка и удаление

Установка разделена на методы:

- `InstallDB` / `UnInstallDB`;
- `InstallEvents` / `UnInstallEvents`;
- `InstallAgents` / `UnInstallAgents`;
- `InstallFiles` / `UnInstallFiles`;
- `InstallMailEvents` / `UnInstallMailEvents`;
- `InstallMailEventsMessage` / `UnInstallMailEventsMessage`;
- `InstallUrlRule` / `UnInstallUrlRule`;
- `InstallUserGroups` / `UnInstallUserGroups`.

Правила:

- модуль регистрируют до установки, если установка использует классы из `lib/`;
- таблицы создают только при отсутствии;
- при наличии ORM-сущностей удаление двухшаговое с вопросом «Оставлять ORM-таблицы?»;
- удаление идет в обратном порядке установки;
- файлы устанавливают через `CopyDirFiles`, как в `vendor.currency` и `vendor.redirect`.

Подробно — в статье `@docs/modules/architecture/module-install-lifecycle.md`.

## 6. Агенты

Агенты модуля размещают в `lib/Agent/`.

```php
<?php

declare(strict_types=1);

namespace Vendor\Module\Agent;

use Bitrix\Main\DI\ServiceLocator;
use Throwable;
use Vendor\Module\Config;
use Vendor\Module\Service\SyncService;

final class RateAgent
{
    public static function run(): string
    {
        if (Config::agentEnabled())
        {
            try
            {
                /** @var SyncService $service */
                $service = ServiceLocator::getInstance()->get(SyncService::class);
                $service->sync();
            }
            catch (Throwable)
            {
            }
        }

        return __METHOD__ . '();';
    }
}
```

Правила:

- публичный статический `run(): string`;
- зависимости — через `ServiceLocator`;
- настройки — через `Config`;
- ошибки ловят и логируют, наружу не выбрасывают;
- периодический агент возвращает `__METHOD__ . '();'`;
- регистрация — в `InstallAgents`, удаление — в `UnInstallAgents`.

Подробно — в статье `@docs/modules/architecture/module-agents.md`.

## 7. Границы `lib/`

Внутренняя архитектура `lib/` может быть разной: Service, Repository, Action, ValueObject и другие слои пока не регламентируются.

Обязательны только:

- `lib/Config.php`;
- `lib/Agent/*`.

## Исключения и legacy

- `include.php` для классов не создают: он допустим только для процедурного API, констант и особых случаев, которые нельзя оформить классом.

## Чек-лист

- [ ] Идентификатор модуля — `vendor.module`.
- [ ] Namespace — `Vendor\Module`.
- [ ] Классы лежат в `lib/`, один класс — один файл.
- [ ] `include.php` не используется для классов.
- [ ] Нет ручных `require` классов из `lib/`.
- [ ] `.settings.php` содержит сервисы и статические настройки.
- [ ] `lib/Config.php` — единая точка чтения параметров.
- [ ] `default_option.php` содержит значения по умолчанию.
- [ ] `options.php` содержит только пользовательские настройки, права и валидацию.
- [ ] Установка разделена на отдельные методы.
- [ ] Таблицы создаются только при отсутствии.
- [ ] При наличии ORM-сущностей удаление двухшаговое с `savedata`.
- [ ] Агенты лежат в `lib/Agent/` и используют `run(): string`.
- [ ] Установка файлов идет через `CopyDirFiles`.

## Связанные разделы

- @docs/modules/architecture/module-settings.md — `.settings.php`, `Config`, `options.php`, `default_option.php`.
- @docs/modules/architecture/module-install-lifecycle.md — установка и удаление модуля.
- @docs/modules/architecture/module-agents.md — агенты модуля.
- @docs/modules/architecture/classes.md — автозагрузка классов.
- @docs/modules/architecture/files.md — структура файлов модуля.
