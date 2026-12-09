---
title: "Установка модуля и пошаговый мастер"
description: "DoInstall, registerModule, InstallDB, InstallEvents, InstallAgents, InstallFiles, пошаговая установка через IncludeAdminFile и проверка существования ORM-таблиц."
ai_summary: "Установка запускает DoInstall из класса модуля: проверяет права и sessid, регистрирует модуль, создает таблицы только при отсутствии, регистрирует события, агентов и файлы. Для параметров администратора установку разбивают на шаги через IncludeAdminFile. Модуль регистрируют до InstallDB, если установка использует классы из lib/."
tags: [bitrix, modules, install, doinstall, registermodule, install-db, wizard]
---

# Установка модуля и пошаговый мастер

## Описание

Перед установкой файлы модуля размещают в `/local/modules/vendor.module/`, затем открывают *Marketplace > Установленные решения* и нажимают *Установить*.

Система запускает `DoInstall()` из класса модуля. Метод:

- проверяет `check_bitrix_sessid()` и права администратора;
- регистрирует модуль через `ModuleManager::registerModule()`;
- создает таблицы и сущности;
- регистрирует события, агентов, файлы, почтовые шаблоны, URL-правила и группы;
- показывает `step.php`.

Полное описание методов и порядка удаления — в статье `@docs/modules/architecture/module-install-lifecycle.md`.

## Границы

- Покрывает: `DoInstall()` — проверку sessid и прав, `ModuleManager::registerModule()`, `InstallDB`, `InstallEvents`, `InstallAgents`, `InstallFiles` и пошаговую установку.
- Не покрывает: удаление модуля и описание класса модуля.
- Удаление — `@docs/modules/architecture/uninstall.md`; класс модуля — `@docs/modules/architecture/description.md`.

## Как выбрать

- Нужны параметры администратора — разбить установку на шаги через `IncludeAdminFile`.
- Таблица уже существует — пропустить создание через `isTableExists()` и `continue`.

## Порядок

```text
1. check_bitrix_sessid(), $USER->IsAdmin()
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

`ModuleManager::registerModule()` вызывают до `InstallDB`, потому что установка может использовать классы из `lib/`.

## InstallDB

`InstallDB()` отвечает только за таблицы и сущности. События и агенты в нем не регистрируют.

```php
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
```

Если таблица уже существует, ее не создают повторно.

## Пошаговая установка

Если перед установкой нужно получить параметры от администратора, установку разбивают на шаги.

- `install/install_step1.php` — форма первого шага;
- `install/index.php` — класс, который показывает форму и обрабатывает второй шаг;
- `install/step.php` — результат установки.

Служебные поля формы: `id`, `install=Y`, `step=2`, `lang`. Перед обработкой проверяют `check_bitrix_sessid()`.

## Антипаттерны

### ❌ Установка без `registerModule()`

**Почему плохо:** таблицы созданы, но модуль не зарегистрирован и не виден в системе.

**Как надо:** вызывать `ModuleManager::registerModule()` до установки.

### ❌ Отсутствие `check_bitrix_sessid()`

**Почему плохо:** установку можно запустить поддельным запросом.

**Как надо:** проверять сессию и права администратора в начале `DoInstall()`.

### ❌ Создание таблицы без проверки существования

**Почему плохо:** повторная установка падает на существующей таблице.

**Как надо:** `isTableExists()` и `continue`.

### ❌ События и агенты в `InstallDB()`

**Почему плохо:** установка становится неразделимой, удаление и повторная установка усложняются.

**Как надо:** отдельные `InstallEvents()` и `InstallAgents()`.

### ❌ Выполнение SQL без обработки ошибок

**Почему плохо:** при ошибке таблицы остаются частично созданными.

**Как надо:** оборачивать установку в `try/catch`, снимать регистрацию модуля и показывать ошибку.

## Чек-лист

- [ ] `check_bitrix_sessid()` и права проверяются в начале `DoInstall()`?
- [ ] `ModuleManager::registerModule()` вызывается до `InstallDB()`?
- [ ] События и агенты вынесены из `InstallDB()`?
- [ ] Установка обернута в `try/catch` со снятием регистрации?

## Связанные разделы

- @docs/modules/architecture/module-install-lifecycle.md — полный жизненный цикл установки и удаления.
- @docs/modules/architecture/uninstall.md — удаление модуля.
- @docs/modules/architecture/description.md — класс модуля.
- @docs/modules/architecture/module-settings.md — настройки модуля.
