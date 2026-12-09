---
title: "Установщик модуля"
description: "Устройство /install/index.php модуля Bitrix: класс vendor_module, DoInstall и DoUninstall, раздельные InstallDB, InstallEvents, InstallAgents, InstallFiles, двухшаговое удаление с savedata."
ai_summary: "Установщик описывает класс-наследник CModule с методами DoInstall, DoUninstall, InstallDB, InstallEvents, InstallAgents, InstallFiles, UnInstallDB и UnInstallEvents. Модуль регистрируют до установки, таблицы создают только при отсутствии. При наличии ORM-сущностей удаление двухшаговое: unstep1.php спрашивает «Оставлять ORM-таблицы?», savedata=Y сохраняет таблицы."
tags: [bitrix, get-started, modules, installer, cmodule, modulmanager, uninstall]
---

# Установщик модуля

## Описание

Файл `/install/index.php` описывает класс модуля — наследник `CModule`. Имя класса — идентификатор модуля с точкой, замененной на подчеркивание:

```text
vendor.module → vendor_module
```

Установщик содержит:

- конструктор с версией, названием и описанием;
- `DoInstall()` и `DoUninstall()`;
- отдельные методы установки сущностей, событий, агентов, файлов, почтовых шаблонов, URL-правил и групп;
- парные `UnInstall*` методы.

Подробный жизненный цикл — в статье `@docs/modules/architecture/module-install-lifecycle.md`.

## Границы

- Покрывает: `/install/index.php` модуля — класс `vendor_module`, `DoInstall`, `DoUninstall`, методы `Install*` и `UnInstall*`, двухшаговое удаление с `savedata`.
- Не покрывает: общие соглашения модуля и полный жизненный цикл установки.
- Жизненный цикл — `@docs/modules/architecture/module-install-lifecycle.md`; соглашения модуля — `@docs/modules/architecture/module-conventions.md`.

## Как выбрать

- Модуль создает ORM-таблицы — делать двухшаговое удаление с `unstep1.php` и `savedata`.
- Сущностей нет — допустим одношаговый `unstep.php`.

## Порядок установки

```text
DoInstall:
1. check_bitrix_sessid(), права администратора
2. ModuleManager::registerModule()
3. InstallDB()
4. InstallEvents()
5. InstallAgents()
6. InstallFiles()
7. InstallMailEvents()
8. InstallMailEventsMessage()
9. InstallUrlRule()
10. InstallUserGroups()
11. step.php
```

Модуль регистрируют до установки: `InstallDB`, `InstallEvents` и `InstallAgents` могут использовать классы из `lib/`.

## Пример

```php
<?php

use Bitrix\Main\Application;
use Bitrix\Main\Context;
use Bitrix\Main\EventManager;
use Bitrix\Main\Localization\Loc;
use Bitrix\Main\ModuleManager;
use Throwable;
use Vendor\Module\Agent\RateAgent;
use Vendor\Module\Handler;

Loc::loadMessages(__FILE__);

class vendor_module extends CModule
{
    public $MODULE_ID = 'vendor.module';
    public $MODULE_VERSION;
    public $MODULE_VERSION_DATE;
    public $MODULE_NAME;
    public $MODULE_DESCRIPTION;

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
        global $APPLICATION, $USER;

        if (!check_bitrix_sessid() || !$USER->IsAdmin())
        {
            $APPLICATION->ThrowException('Недостаточно прав.');

            return;
        }

        try
        {
            ModuleManager::registerModule($this->MODULE_ID);

            $this->InstallDB();
            $this->InstallEvents();
            $this->InstallAgents();
            $this->InstallFiles();
        }
        catch (Throwable $e)
        {
            ModuleManager::unRegisterModule($this->MODULE_ID);
            $APPLICATION->ThrowException($e->getMessage());

            return;
        }

        $APPLICATION->IncludeAdminFile(
            Loc::getMessage('VENDOR_MODULE_INSTALL_TITLE'),
            __DIR__ . '/step.php'
        );
    }

    public function DoUninstall(): void
    {
        global $APPLICATION, $USER;

        if (!check_bitrix_sessid() || !$USER->IsAdmin())
        {
            $APPLICATION->ThrowException('Недостаточно прав.');

            return;
        }

        $request = Context::getCurrent()->getRequest();
        $step = (int)$request->get('step');

        if ($step < 2)
        {
            $APPLICATION->IncludeAdminFile(
                Loc::getMessage('VENDOR_MODULE_UNINSTALL_TITLE'),
                __DIR__ . '/unstep1.php'
            );

            return;
        }

        try
        {
            $this->UnInstallAgents();
            $this->UnInstallEvents();
            $this->UnInstallFiles();

            if ($request->get('savedata') !== 'Y')
            {
                $this->UnInstallDB();
            }

            ModuleManager::unRegisterModule($this->MODULE_ID);
        }
        catch (Throwable $e)
        {
            $APPLICATION->ThrowException($e->getMessage());

            return;
        }

        $APPLICATION->IncludeAdminFile(
            Loc::getMessage('VENDOR_MODULE_UNINSTALL_TITLE'),
            __DIR__ . '/unstep2.php'
        );
    }

    public function InstallDB(): bool
    {
        $connection = Application::getConnection();

        foreach ($this->getModels() as $model)
        {
            $tableName = $model['class']::getTableName();

            if ($connection->isTableExists($tableName))
            {
                continue;
            }

            $model['class']::getEntity()->createDbTable();
        }

        return true;
    }

    public function UnInstallDB(): bool
    {
        $connection = Application::getConnection();

        foreach (array_reverse($this->getModels()) as $model)
        {
            $tableName = $model['class']::getTableName();

            if ($connection->isTableExists($tableName))
            {
                $connection->dropTable($tableName);
            }
        }

        return true;
    }

    public function InstallEvents(): void
    {
        $manager = EventManager::getInstance();

        $manager->registerEventHandler(
            'main',
            'OnPageStart',
            $this->MODULE_ID,
            Handler::class,
            'handle'
        );
    }

    public function UnInstallEvents(): void
    {
        $manager = EventManager::getInstance();

        $manager->unRegisterEventHandler(
            'main',
            'OnPageStart',
            $this->MODULE_ID,
            Handler::class,
            'handle'
        );
    }

    public function InstallAgents(): void
    {
        CAgent::AddAgent(
            RateAgent::class . '::run();',
            $this->MODULE_ID,
            'N',
            43200,
            '',
            'Y',
            '',
            100,
            false,
            false
        );
    }

    public function UnInstallAgents(): void
    {
        CAgent::RemoveAgent(
            RateAgent::class . '::run();',
            $this->MODULE_ID
        );
    }

    public function InstallFiles(): bool
    {
        CopyDirFiles(
            __DIR__ . '/admin',
            $_SERVER['DOCUMENT_ROOT'] . '/bitrix/admin',
            true,
            true
        );

        return true;
    }

    public function UnInstallFiles(): bool
    {
        DeleteDirFiles(
            __DIR__ . '/admin',
            $_SERVER['DOCUMENT_ROOT'] . '/bitrix/admin'
        );

        return true;
    }

    protected function getModels(): array
    {
        return [];
    }
}
```

## Удаление с сохранением таблиц

Если модуль создает ORM-таблицы, удаление двухшаговое. В `unstep1.php` спрашивают: **«Оставлять ORM-таблицы?»**.

```php
<form action="<?= $APPLICATION->GetCurPage() ?>">
    <?= bitrix_sessid_post() ?>
    <input type="hidden" name="lang" value="<?= LANGUAGE_ID ?>">
    <input type="hidden" name="id" value="vendor.module">
    <input type="hidden" name="uninstall" value="Y">
    <input type="hidden" name="step" value="2">

    <p>Оставлять ORM-таблицы?</p>
    <input type="checkbox" name="savedata" value="Y" checked id="savedata">
    <label for="savedata">Сохранить таблицы</label>

    <input type="submit" value="Удалить модуль">
</form>
```

Если сущностей нет, допустим одношаговый `unstep.php`.

## Антипаттерны

### ❌ Удаление всего каталога `/local/components/vendor`

**Почему плохо:** в каталоге пространства имен могут находиться компоненты других модулей.

**Как надо:** удалять только каталог установленного компонента.

### ❌ Агенты без идентификатора модуля

**Почему плохо:** `ModuleManager::unRegisterModule()` не сможет удалить агенты.

**Как надо:** передавать `$this->MODULE_ID` при регистрации.

### ❌ События и агенты в `InstallDB`

**Почему плохо:** установка становится неразделимой.

**Как надо:** отдельные `InstallEvents` и `InstallAgents`.

### ❌ Создание таблицы без проверки существования

**Почему плохо:** повторная установка падает на существующей таблице.

**Как надо:** `isTableExists()` и `continue`.

### ❌ Проверка прав после установки

**Почему плохо:** установку можно запустить неадминистратору.

**Как надо:** проверять `$USER->IsAdmin()` и `check_bitrix_sessid()` в начале.

## Чек-лист

- [ ] `check_bitrix_sessid()` и `$USER->IsAdmin()` проверяются в начале?
- [ ] `ModuleManager::registerModule()` вызывается до `InstallDB()`?
- [ ] Таблица создается только после `isTableExists()`?
- [ ] При регистрации агента передан `$this->MODULE_ID`?
- [ ] `savedata=Y` сохраняет таблицы, а события и файлы удаляются всегда?

## Связанные разделы

- @docs/modules/architecture/module-install-lifecycle.md — полный жизненный цикл установки.
- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/get-started/modules/structure.md — файлы модуля.
- @docs/get-started/modules/overview-and-naming.md — идентификаторы модулей.
