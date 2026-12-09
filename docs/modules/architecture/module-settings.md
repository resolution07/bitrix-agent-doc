---
title: "Настройки и конфигурация модуля: .settings.php, Config, options.php"
description: "Как разделять .settings.php, lib/Config.php, default_option.php и options.php: сервисы и статические настройки, пользовательские опции, значения по умолчанию и внедрение зависимостей."
ai_summary: ".settings.php описывает сервисы и статические настройки модуля, которые не меняются через options.php. lib/Config.php — единая точка чтения Option и Configuration. default_option.php задает значения по умолчанию, options.php — интерфейс пользовательских настроек с проверкой прав и sessid. Сервисы регистрируются через ServiceLocator автоматически после Loader::includeModule."
tags: [bitrix, modules, settings, config, options, servicelocator, default-option]
---

# Настройки и конфигурация модуля: .settings.php, Config, options.php

## Описание

В модуле четыре разных места для настроек. Их нельзя смешивать:

| Файл | Назначение |
|---|---|
| `.settings.php` | Сервисы и статические настройки, которые не меняются из админки |
| `lib/Config.php` | Единая точка чтения параметров модуля |
| `default_option.php` | Значения по умолчанию для `Option` |
| `options.php` | Пользовательские настройки, права и валидация |

## Границы

- Покрывает: четыре места настроек — `.settings.php` с сервисами, `lib/Config.php`, `default_option.php` и `options.php` с правами и валидацией.
- Не покрывает: устройство `Option` и подключение модуля.
- Параметры и `Option` — `@docs/modules/architecture/options.md`; подключение модуля — `@docs/modules/architecture/connect.md`.

## Как выбрать

- Настройка не меняется из админки — `.settings.php` с `readonly => true`.
- Настройка меняется администратором — `Option`, `default_option.php` и `options.php`.
- Зависимости сервиса — через `ServiceLocator::getInstance()->get()` в `constructor`.

## .settings.php

Файл возвращает массив. В нем описывают:

- `services` — сервисы и интерфейсы из `lib/`;
- собственные статические настройки, например список провайдеров.

```php
<?php

declare(strict_types=1);

use Bitrix\Main\DI\ServiceLocator;
use Vendor\Module\Config;
use Vendor\Module\Provider\NBRBProvider;
use Vendor\Module\Provider\ProviderRegistry;
use Vendor\Module\Repository\RateRepository;
use Vendor\Module\Repository\RateRepositoryInterface;
use Vendor\Module\Service\RateService;

return [
    'providers' => [
        'value' => [
            NBRBProvider::class,
        ],
        'readonly' => true,
    ],
    'services' => [
        'value' => [
            ProviderRegistry::class => [
                'constructor' => static fn(): ProviderRegistry => new ProviderRegistry(
                    Config::providers()
                ),
            ],
            RateRepositoryInterface::class => [
                'constructor' => static fn(): RateRepositoryInterface => new RateRepository(),
            ],
            RateService::class => [
                'constructor' => static fn(): RateService => new RateService(
                    ServiceLocator::getInstance()->get(RateRepositoryInterface::class)
                ),
            ],
        ],
        'readonly' => true,
    ],
];
```

Правила:

- файл только декларирует конфигурацию;
- никаких `Loader::includeModule`, запросов, записи в БД и `echo`;
- сервисы описывают через `constructor`;
- зависимости получают через `ServiceLocator::getInstance()->get()`;
- для сервисов и статических настроек используют `value` и `readonly => true`;
- регистрация сервисов происходит автоматически после `Loader::includeModule()` через `ServiceLocator::registerByModuleSettings()`;
- `.settings.php` не заменяет `options.php`.

### ❌ Побочные эффекты в `.settings.php`

```php
// Плохо
Loader::includeModule('vendor.other');
```

**Почему плохо:** файл конфигурации превращается в точку выполнения кода, появляются скрытые зависимости и риск рекурсии.

**Как надо:** только массив конфигурации. Зависимые модули подключают в точке входа сценария.

### ❌ Пользовательские настройки в `.settings.php`

**Почему плохо:** администратор не сможет изменить значение через `options.php`, а многосайтовость не будет работать.

**Как надо:** пользовательские настройки — в `Option`, статические — в `.settings.php`.

## lib/Config.php

`Config` — единственная точка чтения параметров модуля.

```php
<?php

declare(strict_types=1);

namespace Vendor\Module;

use Bitrix\Main\Config\Configuration;
use Bitrix\Main\Config\Option;

final class Config
{
    public const string MODULE_ID = 'vendor.module';

    private static function get(string $name, string $default = ''): string
    {
        return Option::get(self::MODULE_ID, $name, $default);
    }

    private static function set(string $name, string $value): void
    {
        Option::set(self::MODULE_ID, $name, $value);
    }

    public static function agentEnabled(): bool
    {
        return self::get('AGENT_ENABLED', 'Y') === 'Y';
    }

    public static function httpTimeout(): int
    {
        return max(1, min(120, (int)self::get('HTTP_TIMEOUT', '15')));
    }

    /**
     * @return list<class-string>
     */
    public static function providers(): array
    {
        $providers = Configuration::getInstance(self::MODULE_ID)->get('providers');

        return is_array($providers) ? array_values($providers) : [];
    }
}
```

Правила:

- один `Config` на модуль;
- `MODULE_ID` и общие константы;
- приватные `get()` / `set()` через `Option`;
- типизированные геттеры;
- методы служебной записи статусов, если они нужны;
- статические настройки читают через `Configuration::getInstance(self::MODULE_ID)->get()`;
- бизнес-код не вызывает `Option::get()` напрямую.

### ❌ `Option::get()` в каждом классе

**Почему плохо:** имена параметров, значения по умолчанию и приведение типов размазаны по модулю.

**Как надо:** все чтения — через `Config`.

## default_option.php

Файл задает значения по умолчанию для `Option`.

```php
<?php

$vendor_module_default_option = [
    'AGENT_ENABLED' => 'Y',
    'HTTP_TIMEOUT' => '15',
    'CURRENCIES' => 'USD,EUR,RUB',
];
```

Имя переменной — идентификатор модуля с точкой, замененной на подчеркивание, плюс `_default_option`.

Правила:

- только простые значения;
- без логики и запросов;
- значения совпадают с реальными ожиданиями `Config`;
- повторно те же значения в `Config` не дублируют, если они уже есть в `default_option.php`.

## options.php

`options.php` — страница пользовательских настроек.

Правила:

- `require` пролога админки;
- `Loader::includeModule()`;
- проверка прав через `$APPLICATION->GetGroupRight()`;
- проверка `check_bitrix_sessid()` перед записью;
- валидация значений;
- запись через `Option::set()` или методы `Config`;
- использование `Config` для чтения и констант;
- вывод через `CAdminTabControl` или стандартную форму.

```php
<?php

declare(strict_types=1);

use Bitrix\Main\Config\Option;
use Bitrix\Main\Context;
use Bitrix\Main\Loader;
use Vendor\Module\Config;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_admin_before.php';

Loader::includeModule('vendor.module');

$moduleId = Config::MODULE_ID;
$request = Context::getCurrent()->getRequest();
$rights = $APPLICATION->GetGroupRight($moduleId);

if ($rights < 'R')
{
    $APPLICATION->AuthForm('Доступ запрещен');
}

if ($request->isPost() && check_bitrix_sessid() && $rights >= 'W')
{
    $timeout = max(1, min(120, (int)$request->getPost('HTTP_TIMEOUT')));
    Option::set($moduleId, 'HTTP_TIMEOUT', (string)$timeout);
}
```

### ❌ Хранение статических настроек в `Option`

**Почему плохо:** настройка, которая не должна меняться из админки, становится доступна для изменения и попадает в базу.

**Как надо:** статические настройки — в `.settings.php`.

## Чек-лист

- [ ] `.settings.php` содержит только массив конфигурации.
- [ ] В `.settings.php` нет `Loader::includeModule`, запросов и записи в БД.
- [ ] Сервисы описаны через `services` → `value` → `constructor`.
- [ ] Для сервисов и статических настроек указан `readonly => true`.
- [ ] `lib/Config.php` — единая точка чтения `Option` и `Configuration`.
- [ ] `default_option.php` содержит значения по умолчанию.
- [ ] `options.php` проверяет права и `check_bitrix_sessid()`.
- [ ] Пользовательские настройки хранятся в `Option`.
- [ ] Статические настройки не дублируются в `Option`.

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/options.md — параметры модуля и `Option`.
- @docs/modules/architecture/connect.md — подключение модуля.
- @docs/modules/architecture/module-install-lifecycle.md — установка модуля.
