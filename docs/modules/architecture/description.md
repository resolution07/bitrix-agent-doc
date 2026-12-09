---
title: "Описание модуля: index.php и версия"
description: "Класс-наследник CModule в install/index.php, обязательные свойства MODULE_*, методы DoInstall и DoUninstall, регистрация до установки, файл version.php."
ai_summary: "Модуль регистрируется файлом /install/index.php с классом-наследником CModule. Имя класса — ID модуля с точкой, замененной на подчеркивание. Задают MODULE_ID, MODULE_VERSION, MODULE_VERSION_DATE, MODULE_NAME, MODULE_DESCRIPTION, MODULE_GROUP_RIGHTS и методы DoInstall/DoUninstall. Модуль регистрируют до InstallDB, если установка использует классы из lib/."
tags: [bitrix, modules, cmodule, index, version, install]
---

# Описание модуля: index.php и версия

## Описание

Чтобы зарегистрировать модуль, создают файл `install/index.php` в папке `/local/modules/ID_модуля/`. Файл содержит класс — наследник `CModule`.

Имя класса совпадает с идентификатором модуля, где точка заменена на нижнее подчеркивание:

```text
vendor.module → vendor_module
```

В классе задают обязательные свойства:

- `MODULE_ID`;
- `MODULE_VERSION`;
- `MODULE_VERSION_DATE`;
- `MODULE_NAME`;
- `MODULE_DESCRIPTION`;
- `MODULE_GROUP_RIGHTS`.

Название и описание хранят в языковом файле `/lang/<код_языка>/install/index.php`.

## Границы

- Покрывает: `install/index.php` с классом-наследником `CModule`, свойства `MODULE_*`, методы `DoInstall` и `DoUninstall`, файл `version.php`.
- Не покрывает: пошаговую установку и удаление модуля.
- Установка — `@docs/modules/architecture/install.md`; удаление — `@docs/modules/architecture/uninstall.md`.

## Как выбрать

- Нужны название и описание — хранить их в `/lang/<код_языка>/install/index.php` и читать через `Loc`.
- Установка использует классы из `lib/` — регистрировать модуль до `InstallDB`.

## Пример

```php
<?php

$arModuleVersion = [
    'VERSION' => '1.0.0',
    'VERSION_DATE' => '2026-01-01 12:00:00',
];
```

```php
<?php

use Bitrix\Main\Localization\Loc;
use Bitrix\Main\ModuleManager;

class vendor_module extends CModule
{
    public $MODULE_ID = 'vendor.module';
    public $MODULE_VERSION;
    public $MODULE_VERSION_DATE;
    public $MODULE_NAME;
    public $MODULE_DESCRIPTION;
    public $MODULE_GROUP_RIGHTS = 'Y';

    public function __construct()
    {
        $arModuleVersion = [];
        include __DIR__ . '/version.php';

        $this->MODULE_VERSION = $arModuleVersion['VERSION'];
        $this->MODULE_VERSION_DATE = $arModuleVersion['VERSION_DATE'];
        $this->MODULE_NAME = Loc::getMessage('VENDOR_MODULE_NAME');
        $this->MODULE_DESCRIPTION = Loc::getMessage('VENDOR_MODULE_DESCRIPTION');
    }

    public function DoInstall(): void
    {
        ModuleManager::registerModule($this->MODULE_ID);

        $this->InstallDB();
        $this->InstallEvents();
        $this->InstallAgents();
        $this->InstallFiles();
    }

    public function DoUninstall(): void
    {
        $this->UnInstallAgents();
        $this->UnInstallEvents();
        $this->UnInstallFiles();
        $this->UnInstallDB();

        ModuleManager::unRegisterModule($this->MODULE_ID);
    }
}
```

В реальном `DoInstall()` и `DoUninstall()` добавляют проверку прав и `check_bitrix_sessid()`, обработку `Throwable` и шаги `step.php` / `unstep1.php` / `unstep2.php`.

## Антипаттерны

### ❌ Имя класса не совпадает с `ID` модуля

**Почему плохо:** система не сопоставит класс и модуль, установка не запустится.

**Как надо:** заменять точку на подчеркивание: `vendor.module` → `vendor_module`.

### ❌ Текст названия прямо в свойствах, без `Loc`

**Почему плохо:** интерфейс нельзя локализовать.

**Как надо:** хранить строки в языковом файле и использовать `Loc::getMessage()`.

### ❌ Версия в двух местах

**Почему плохо:** `MODULE_VERSION` и `version.php` расходятся, обновления определяются неверно.

**Как надо:** хранить версию только в `version.php` и подключать ее в конструкторе.

### ❌ Регистрация модуля после `InstallDB`

**Почему плохо:** если `InstallDB` использует классы из `lib/`, namespace еще не зарегистрирован и автозагрузка не работает.

**Как надо:** `ModuleManager::registerModule()` до `InstallDB()`.

## Чек-лист

- [ ] Имя класса совпадает с `MODULE_ID`, точка заменена на подчеркивание?
- [ ] `MODULE_GROUP_RIGHTS` задан в классе?
- [ ] Версия хранится только в `version.php`?
- [ ] Название и описание берутся через `Loc::getMessage()`?

## Связанные разделы

- @docs/modules/architecture/module-install-lifecycle.md — полный жизненный цикл.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/uninstall.md — удаление модуля.
- @docs/modules/architecture/localization.md — языковые файлы.
- @docs/modules/architecture/module-conventions.md — общие правила модуля.
