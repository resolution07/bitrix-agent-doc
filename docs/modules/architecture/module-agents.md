---
title: "Агенты модуля Bitrix: lib/Agent и регистрация"
description: "Классовый агент модуля в lib/Agent: namespace, статический run, ServiceLocator, Config, обработка ошибок, CAgent::AddAgent в InstallAgents и CAgent::RemoveAgent в UnInstallAgents."
ai_summary: "Агенты модуля лежат в lib/Agent и имеют namespace Vendor\\Module\\Agent. Класс реализует public static run(): string, получает зависимости через ServiceLocator, настройки через Config, ловит Throwable и возвращает __METHOD__ . '();' для самоповтора. Регистрация — CAgent::AddAgent в InstallAgents, удаление — CAgent::RemoveAgent в UnInstallAgents."
tags: [bitrix, modules, agents, lib, servicelocator, cagent, install]
---

# Агенты модуля Bitrix: lib/Agent и регистрация

## Описание

Агент — периодическая задача модуля. В новом коде агент оформляют классом в `lib/Agent/`, а не функцией в `include.php` или `init.php`.

```text
/local/modules/vendor.module/
├── lib/
│   ├── Agent/
│   │   └── RateAgent.php
│   └── Service/
│       └── SyncService.php
└── install/
    └── index.php
```

## Границы

- Покрывает: агент модуля в `lib/Agent/` — namespace `Vendor\Module\Agent`, `public static function run(): string`, `ServiceLocator`, `Config`, регистрацию и удаление через `CAgent`.
- Не покрывает: общие сведения об агентах и установку модуля.
- Общие сведения об агентах — `@docs/framework/background-jobs/agent-functions.md`; установка — `@docs/modules/architecture/module-install-lifecycle.md`.

## Как выбрать

- Задача периодическая — возвращать `__METHOD__ . '();'`; одноразовая — пустую строку `''`.
- Агенту нужны зависимости — получать их через `ServiceLocator`, а не создавать через `new`.

## Класс агента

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
                // Причина записана в лог и в служебную настройку.
            }
        }

        return __METHOD__ . '();';
    }
}
```

Правила:

- namespace `Vendor\Module\Agent`;
- файл `lib/Agent/RateAgent.php`;
- класс `final`;
- публичный статический метод `run(): string`;
- зависимости получают через `ServiceLocator`;
- настройки читают через `Config`;
- бизнес-логики в агенте нет — только вызов сервиса;
- ошибки ловят `Throwable` и логируют;
- наружу исключение не выбрасывают;
- периодический агент возвращает `__METHOD__ . '();'`;
- одноразовый агент возвращает пустую строку `''`.

### ❌ Бизнес-логика в агенте

**Почему плохо:** агент трудно тестировать, он смешивает расписание и предметную логику.

**Как надо:** агент вызывает один сервисный метод.

### ❌ Функция агента в `include.php` или `init.php`

**Почему плохо:** функция не относится к классам модуля, не автозагружается и хуже переносится.

**Как надо:** класс в `lib/Agent/` и `Loader::includeModule()`.

## Регистрация при установке

```php
public function InstallAgents(): void
{
    $nextExec = new DateTime();
    $nextExec->add('10 minutes');

    $agentId = CAgent::AddAgent(
        RateAgent::class . '::run();',
        $this->MODULE_ID,
        'N',
        43200,
        '',
        'Y',
        ConvertTimeStamp($nextExec->getTimestamp(), 'FULL'),
        100,
        false,
        false
    );

    if (!$agentId)
    {
        throw new RuntimeException('Не удалось зарегистрировать агента.');
    }
}
```

Правила:

- имя агента — `AgentClass::class . '::run();'`;
- модуль обязателен: `$this->MODULE_ID`;
- периодичность и первый запуск задают в `InstallAgents`;
- `user_id = false` — системный агент;
- `existError = false` — повторная установка не падает на уже существующем агенте;
- при ошибке регистрации выбрасывают исключение;
- настройки интервала можно хранить в константах или `Config`.

## Удаление при удалении модуля

```php
public function UnInstallAgents(): void
{
    CAgent::RemoveAgent(
        RateAgent::class . '::run();',
        $this->MODULE_ID
    );
}
```

Если у модуля несколько агентов, удаляют каждый по имени. `CAgent::RemoveModuleAgents($this->MODULE_ID)` можно вызвать как страховку, но точное удаление предпочтительнее.

## Несколько агентов

Один файл — один агент. Для нескольких задач создают отдельные классы:

```text
lib/Agent/CleanupAgent.php
lib/Agent/SyncAgent.php
lib/Agent/NotifyAgent.php
```

Каждый агент регистрируют и удаляют отдельно.

## Антипаттерны

### ❌ Агент создает зависимости через `new` вручную

**Почему плохо:** зависимости не подменяются, конфигурация дублируется, тестирование усложняется.

**Как надо:** `ServiceLocator::getInstance()->get(Service::class)`.

### ❌ Агент пробрасывает исключение наружу

**Почему плохо:** ошибка ломает выполнение агента и может скрыть повторный запуск.

**Как надо:** `try/catch Throwable`, логирование и возврат строки самоповтора.

### ❌ Агент не возвращает строку

**Почему плохо:** периодический агент не перезапустится.

**Как надо:** возвращать `__METHOD__ . '();'` для периодической задачи.

### ❌ Агент без модуля при регистрации

**Почему плохо:** `ModuleManager::unRegisterModule()` не удалит агент.

**Как надо:** передавать `$this->MODULE_ID`.

## Исключения и legacy

- Агент-функция в `include.php` или `init.php` — устаревший подход: функция не автозагружается. Новый агент оформляют классом в `lib/Agent/`.

## Чек-лист

- [ ] Агент лежит в `lib/Agent/`.
- [ ] Namespace — `Vendor\Module\Agent`.
- [ ] Класс `final`.
- [ ] Метод `public static function run(): string`.
- [ ] Зависимости получены через `ServiceLocator`.
- [ ] Настройки прочитаны через `Config`.
- [ ] Ошибки пойманы `Throwable` и залогированы.
- [ ] Периодический агент возвращает `__METHOD__ . '();'`.
- [ ] Агент зарегистрирован в `InstallAgents`.
- [ ] Агент удален в `UnInstallAgents`.
- [ ] При регистрации передан `$this->MODULE_ID`.
- [ ] Нет ручного `require` класса агента.

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/module-install-lifecycle.md — установка и удаление модуля.
- @docs/modules/architecture/module-settings.md — `Config` и `ServiceLocator`.
- @docs/framework/background-jobs/agent-functions.md — общие сведения об агентах.
