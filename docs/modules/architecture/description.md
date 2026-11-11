---
title: "Описание модуля: index.php и версия"
description: "Класс-наследник CModule в install/index.php, обязательные свойства MODULE_*, методы DoInstall и DoUninstall, файл version.php."
ai_summary: "Модуль регистрируется файлом /install/index.php с классом-наследником CModule. Имя класса — ID модуля с точкой, замененной на подчеркивание. Задают MODULE_ID, MODULE_VERSION, MODULE_VERSION_DATE, MODULE_NAME, MODULE_DESCRIPTION, MODULE_GROUP_RIGHTS и методы DoInstall/DoUninstall."
tags: [bitrix, modules, cmodule, index, version]
---

# Описание модуля: index.php и версия

## Описание

Чтобы зарегистрировать модуль в системе, создают файл описания `index.php`
в папке `/local/modules/ID_модуля/install/`. Файл содержит класс — наследник
базового класса `CModule` из Главного модуля. Имя класса должно совпадать
с `ID` модуля с заменой точки на нижнее подчеркивание: для `company.module`
класс называется `company_module`.

В классе задают обязательные свойства: `MODULE_ID` (идентификатор модуля),
`MODULE_VERSION` (версия в формате `XX.XX.XX`), `MODULE_VERSION_DATE`
(дата выпуска `ГГГГ-ММ-ДД ЧЧ:МИ:СС`), `MODULE_NAME`, `MODULE_DESCRIPTION`
и `MODULE_GROUP_RIGHTS` (`Y` — модуль использует собственные права доступа).

Значения `MODULE_NAME` и `MODULE_DESCRIPTION` рекомендуется хранить
в языковом файле. Для класса из `/install/index.php` языковой файл находится
по пути `/lang/<код_языка>/install/index.php`. При построении списка модулей
система создает объект класса и выводит значения этих свойств.

Также описывают логику двух обязательных методов: `DoInstall()` устанавливает
модуль, `DoUninstall()` удаляет его.

Информацию о версии хранит `install/version.php`; он подключается
в конструкторе класса модуля.

## Параметры

- `MODULE_ID` — идентификатор модуля.
- `MODULE_VERSION`, `MODULE_VERSION_DATE` — версия и дата.
- `MODULE_NAME`, `MODULE_DESCRIPTION` — название и описание.
- `MODULE_GROUP_RIGHTS` — `Y` для собственных прав.
- `DoInstall()`, `DoUninstall()` — обязательные методы.
- `$arModuleVersion['VERSION']`, `['VERSION_DATE']` — данные версии.

## Пример

```php
<?php
$arModuleVersion = [
    'VERSION' => '1.0.0',
    'VERSION_DATE' => '2023-12-01 12:00:00',
];
```

```php
class vendor_modulename extends CModule
{
    public $MODULE_ID = 'vendor.modulename';

    public function __construct()
    {
        $this->MODULE_NAME = Loc::getMessage('VENDOR_MODULENAME_MODULE_NAME');
        $this->MODULE_DESCRIPTION = Loc::getMessage('VENDOR_MODULENAME_MODULE_DESC');

        include(__DIR__ . '/version.php');

        if (isset($arModuleVersion['VERSION']))
        {
            $this->MODULE_VERSION = $arModuleVersion['VERSION'];
            $this->MODULE_VERSION_DATE = $arModuleVersion['VERSION_DATE'] ?? null;
        }
    }

    public function DoInstall()
    {
        $this->InstallDB();
        $this->InstallFiles();

        RegisterModule($this->MODULE_ID);
    }

    public function DoUninstall()
    {
        $this->UnInstallDB();
        $this->UnInstallFiles();

        UnRegisterModule($this->MODULE_ID);
    }
}
```

## Антипаттерны

### ❌ Имя класса не совпадает с `ID` модуля
**Почему плохо:** система не сопоставит класс и модуль, установка
не запустится.
**Как надо:** заменять точку на подчеркивание: `vendor.module` →
`vendor_module`.

### ❌ Текст названия прямо в свойствах, без `Loc`
**Почему плохо:** интерфейс нельзя локализовать, а при смене языка название
останется на одном языке.
**Как надо:** хранить строки в языковом файле и использовать `Loc::getMessage()`.

### ❌ Версия в двух местах
**Почему плохо:** `MODULE_VERSION` и `version.php` расходятся, и обновления
определяются неверно.
**Как надо:** хранить версию только в `version.php` и подключать ее
в конструкторе.

## Связанные разделы

- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/uninstall.md — удаление модуля.
- @docs/modules/architecture/localization.md — языковые файлы.
