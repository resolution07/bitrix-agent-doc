---
title: "Установка модуля и пошаговый мастер"
description: "DoInstall, RegisterModule, InstallDB и InstallFiles, пошаговая установка через IncludeAdminFile, служебные поля формы и обработка шагов."
ai_summary: "Установка запускает DoInstall из класса модуля: создает таблицы, копирует файлы, регистрирует модуль. Для параметров администратора установку разбивают на шаги: install_step1.php с полями install=Y и step=2, а DoInstall читает запрос и выполняет установку."
tags: [bitrix, modules, install, doinstall, wizard]
---

# Установка модуля и пошаговый мастер

## Описание

Перед установкой размещают файлы модуля в `/local/modules/ваш.модуль/`, затем
переходят в раздел *Marketplace > Установленные решения* и нажимают
*Установить*.

Во время установки система запускает `DoInstall()` из класса модуля. Метод
выполняет действия, описанные в классе: регистрацию модуля через
`RegisterModule()`, создание таблиц в базе данных, регистрацию обработчиков
событий, копирование файлов.

**Пошаговая установка.** Если перед установкой нужно получить параметры
от администратора, установку разбивают на шаги. На первом шаге `DoInstall()`
показывает административную форму через `$APPLICATION->IncludeAdminFile()`.
Форма передает скрытые поля `install=Y`, `step=2` и параметры установки.
На втором шаге `DoInstall()` читает значения из запроса и выполняет установку.

Для пошаговой установки создают два файла: `/install/install_step1.php` —
форма первого шага и `/install/index.php` — описание модуля с классом, который
показывает форму и обрабатывает второй шаг.

Служебные поля формы: `id` — модуль, `install=Y` — действие установки,
`step=2` — переход ко второму шагу, `lang` — язык административного
интерфейса. Перед обработкой проверяют `check_bitrix_sessid()`.

## Параметры

- `DoInstall()` — точка входа установки.
- `RegisterModule($MODULE_ID)` — регистрация в системе.
- `InstallDB()`, `InstallFiles()` — таблицы и файлы.
- `IncludeAdminFile($title, $path)` — вывод шага мастера.
- `install=Y`, `step=2`, `lang`, `id` — служебные поля формы.
- `check_bitrix_sessid()` — проверка сессии.

## Пример

```php
<?php
// Файл: /local/modules/company.module/install/install_step1.php
?>
<form action="<?= $APPLICATION->GetCurPage() ?>">
    <?= bitrix_sessid_post() ?>
    <input type="hidden" name="lang" value="<?= LANG ?>">
    <input type="hidden" name="id" value="company.module">
    <input type="hidden" name="install" value="Y">
    <input type="hidden" name="step" value="2">

    <p>
        <input type="checkbox" name="create_demo_data" id="create_demo_data" value="Y">
        <label for="create_demo_data">Создать демонстрационные данные</label>
    </p>

    <input type="submit" name="inst" value="Установить модуль">
</form>
```

```php
public function DoInstall()
{
    global $APPLICATION;

    if (!check_bitrix_sessid())
    {
        return false;
    }

    $step = (int)($_REQUEST['step'] ?? 1);

    if ($step < 2)
    {
        $APPLICATION->IncludeAdminFile(
            'Установка модуля',
            __DIR__ . '/install_step1.php'
        );

        return true;
    }

    $this->InstallDB([
        'createDemoData' => $_REQUEST['create_demo_data'] ?? 'N',
    ]);
    $this->InstallFiles();

    RegisterModule($this->MODULE_ID);

    return true;
}
```

## Антипаттерны

### ❌ Установка без `RegisterModule()`
**Почему плохо:** таблицы созданы, но модуль не зарегистрирован и не виден
в системе.
**Как надо:** вызывать `RegisterModule($this->MODULE_ID)` после успешной
установки данных.

### ❌ Отсутствие `check_bitrix_sessid()`
**Почему плохо:** установку можно запустить поддельным запросом (CSRF).
**Как надо:** проверять сессию в начале `DoInstall()` и `DoUninstall()`.

### ❌ Выполнение SQL без обработки ошибок
**Почему плохо:** при ошибке скрипта таблицы остаются частично созданными,
а установка считается успешной.
**Как надо:** читать результат `executeSqlBatch()` и выбрасывать исключение
через `$APPLICATION->ThrowException()`.

## Связанные разделы

- @docs/modules/architecture/uninstall.md — удаление модуля.
- @docs/modules/architecture/description.md — класс модуля.
- @docs/modules/architecture/options.md — параметры модуля.
