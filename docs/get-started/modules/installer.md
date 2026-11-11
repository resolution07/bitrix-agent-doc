---
title: "Установщик модуля"
description: "Устройство /install/index.php модуля Bitrix: класс my_module, DoInstall и DoUninstall, InstallDB, InstallFiles с CopyDirFiles, step.php и unstep.php."
ai_summary: "Установщик описывает класс-наследник CModule с методами DoInstall, DoUninstall, InstallDB, UnInstallDB, InstallFiles и UnInstallFiles. InstallFiles копирует компонент в /local/components/ через CopyDirFiles, UnInstallFiles удаляет только каталог компонента. Регистрация идет через ModuleManager."
tags: [bitrix, get-started, modules, installer, modulmanager, copydirfiles]
---

# Установщик модуля

## Описание

Файл `/install/index.php` описывает класс модуля. Класс `my_module` состоит из конструктора, который загружает файл `version.php`, название и описание модуля, методов установки и удаления `DoInstall()` и `DoUninstall()`, методов работы с базой данных `InstallDB()` и `UnInstallDB()`, методов работы с файлами `InstallFiles()` и `UnInstallFiles()`.

Установщик сочетает актуальный объектный API и классический API. Класс `CModule` и метод `$APPLICATION->IncludeAdminFile()` входят в классический контракт установки модулей, прямой замены для них в актуальном объектном API нет.

Функция `CopyDirFiles()` рекурсивно копирует файлы установки. В классе `Bitrix\Main\IO\Directory` нет метода для такого копирования. Для регистрации модуля, локализации и удаления каталога компонента используются классы `ModuleManager`, `Loc` и `Directory`.

В метод `InstallFiles()` добавляют вызов `CopyDirFiles`: он скопирует компонент `my:user.card` из папки установки модуля в рабочую папку `/local/components/`. В методе `UnInstallFiles()` удаляют только каталог установленного компонента `/local/components/my/user.card`, но не каталог пространства имен `/local/components/my`, потому что в нем могут находиться компоненты других модулей.

## Параметры

- `DoInstall()` — регистрирует модуль, устанавливает БД и файлы, показывает `step.php`.
- `DoUninstall()` — удаляет файлы и БД, снимает регистрацию, показывает `unstep.php`.
- `InstallDB()` / `UnInstallDB()` — точки расширения для обработчиков событий, агентов и пользовательских полей.
- `InstallFiles()` / `UnInstallFiles()` — копирование и удаление файлов компонентов.
- `ModuleManager::registerModule()` / `unRegisterModule()` — регистрация модуля.

## Пример

```php
<?php

use Bitrix\Main\Application;
use Bitrix\Main\IO\Directory;
use Bitrix\Main\Localization\Loc;
use Bitrix\Main\ModuleManager;

Loc::loadMessages(__FILE__);

class my_module extends CModule
{
    public $MODULE_ID = 'my.module';
    public $MODULE_VERSION;
    public $MODULE_VERSION_DATE;
    public $MODULE_NAME;
    public $MODULE_DESCRIPTION;
    public $PARTNER_NAME = 'My Company';
    public $PARTNER_URI = 'https://example.com';

    public function __construct()
    {
        include __DIR__ . '/version.php';

        if (isset($arModuleVersion['VERSION'], $arModuleVersion['VERSION_DATE']))
        {
            $this->MODULE_VERSION = $arModuleVersion['VERSION'];
            $this->MODULE_VERSION_DATE = $arModuleVersion['VERSION_DATE'];
        }

        $this->MODULE_NAME = Loc::getMessage('MY_MODULE_MODULE_NAME');
        $this->MODULE_DESCRIPTION = Loc::getMessage('MY_MODULE_MODULE_DESCRIPTION');
    }

    public function DoInstall()
    {
        global $USER, $APPLICATION;

        if (!$USER->IsAdmin())
        {
            return;
        }

        ModuleManager::registerModule($this->MODULE_ID);

        $this->InstallDB();
        $this->InstallFiles();

        $APPLICATION->IncludeAdminFile(
            'Установка модуля ' . $this->MODULE_NAME,
            __DIR__ . '/step.php'
        );
    }

    public function DoUninstall()
    {
        global $USER, $APPLICATION;

        if (!$USER->IsAdmin())
        {
            return;
        }

        $this->UnInstallFiles();
        $this->UnInstallDB();

        ModuleManager::unRegisterModule($this->MODULE_ID);

        $APPLICATION->IncludeAdminFile(
            'Удаление модуля ' . $this->MODULE_NAME,
            __DIR__ . '/unstep.php'
        );
    }

    public function InstallFiles()
    {
        CopyDirFiles(
            $_SERVER['DOCUMENT_ROOT'] . '/local/modules/my.module/install/components',
            $_SERVER['DOCUMENT_ROOT'] . '/local/components',
            true,
            true
        );
    }

    public function UnInstallFiles()
    {
        Directory::deleteDirectory(
            Application::getDocumentRoot() . '/local/components/my/user.card'
        );

        return true;
    }
}
?>
```

Методы `InstallDB()` и `UnInstallDB()` — точки расширения установщика: добавьте в них регистрацию и удаление обработчиков событий, пользовательских полей и других данных. Передавайте идентификатор модуля при регистрации агентов: `ModuleManager::unRegisterModule()` автоматически удалит такие агенты при удалении модуля.

## Антипаттерны

### ❌ Удаление всего каталога `/local/components/my`
**Почему плохо:** в каталоге пространства имен могут находиться компоненты других модулей, и они будут удалены вместе с вашим.
**Как надо:** удалять только каталог установленного компонента `/local/components/my/user.card`.

### ❌ Агенты без идентификатора модуля
**Почему плохо:** `ModuleManager::unRegisterModule()` не сможет автоматически удалить агенты, и они останутся работать после удаления модуля.
**Как надо:** передавать идентификатор модуля при регистрации агентов.

### ❌ Проверка прав после установки
**Почему плохо:** `DoInstall()` без проверки `$USER->IsAdmin()` позволяет запустить установку неадминистратору.
**Как надо:** проверять права в начале метода и выходить при их отсутствии.

## Связанные разделы

- @docs/get-started/modules/structure.md — файлы модуля.
- @docs/get-started/modules/overview-and-naming.md — идентификаторы модулей.
- @docs/get-started/controllers/ajax-actions.md — контроллеры модуля.
