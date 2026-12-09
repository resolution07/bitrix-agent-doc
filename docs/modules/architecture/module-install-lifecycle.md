---
title: "Жизненный цикл установки и удаления модуля Bitrix"
description: "DoInstall и DoUninstall: регистрация модуля, InstallDB, InstallEvents, InstallAgents, InstallFiles, почтовые шаблоны, URL-правила, группы, идемпотентное создание таблиц и двухшаговое удаление с savedata."
ai_summary: "Установка модуля идет в порядке: регистрация, InstallDB, InstallEvents, InstallAgents, InstallFiles, InstallMailEvents, InstallMailEventsMessage, InstallUrlRule, InstallUserGroups. ORM-таблицы создают только если их нет. Если модуль создает сущности, удаление двухшаговое: форма спрашивает «Оставлять ORM-таблицы?», savedata=Y сохраняет таблицы. Удаление идет в обратном порядке установки."
tags: [bitrix, modules, install, uninstall, install-db, entities, events, agents, files]
---

# Жизненный цикл установки и удаления модуля Bitrix

## Описание

Установщик модуля — класс в `/install/index.php`, наследник `CModule`. Имя класса — идентификатор модуля с заменой точки на подчеркивание.

```php
<?php

class vendor_module extends CModule
{
}
```

## Границы

- Покрывает: `DoInstall` и `DoUninstall` по шагам — регистрация, `InstallDB`, события, агенты, файлы, почта, URL, группы и двухшаговое удаление с `savedata`.
- Не покрывает: соглашения проектирования модуля и настройки модуля.
- Соглашения — `@docs/modules/architecture/module-conventions.md`; установка — `@docs/modules/architecture/install.md`.

## Как выбрать

- Модуль создает ORM-таблицы — двухшаговое удаление с `unstep1.php` и `savedata`.
- Сущностей нет — допустим одношаговый `unstep.php`.

## Общий порядок установки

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

`ModuleManager::registerModule()` идет до установки, потому что `InstallDB`, `InstallEvents` и `InstallAgents` могут использовать классы из `lib/`. Без регистрации `Loader::includeModule()` не загрузит namespace модуля.

При ошибке установку прерывают, снимают регистрацию и показывают сообщение.

```php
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
        $this->InstallMailEvents();
        $this->InstallMailEventsMessage();
        $this->InstallUrlRule();
        $this->InstallUserGroups();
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
```

## Общий порядок удаления

Удаление идет в обратном порядке установки:

```text
DoUninstall:
1. check_bitrix_sessid(), права администратора
2. UnInstallMailEventsMessage()
3. UnInstallMailEvents()
4. UnInstallUrlRule()
5. UnInstallUserGroups()
6. UnInstallAgents()
7. UnInstallEvents()
8. UnInstallFiles()
9. UnInstallDB() — если savedata != Y
10. ModuleManager::unRegisterModule()
11. unstep2.php
```

Если модуль создает ORM-таблицы или другие сущности, удаление двухшаговое:

- `unstep1.php` спрашивает: **«Оставлять ORM-таблицы?»**;
- флаг `savedata=Y` сохраняет таблицы;
- `savedata=N` удаляет таблицы;
- события, агенты, файлы и регистрация удаляются в любом случае.

Если сущностей нет, допустим одношаговый `unstep.php`.

```php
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
        $this->UnInstallMailEventsMessage();
        $this->UnInstallMailEvents();
        $this->UnInstallUrlRule();
        $this->UnInstallUserGroups();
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
```

## InstallDB и ORM-сущности

`InstallDB` отвечает только за таблицы, HL-блоки и другие сущности. События, агенты и файлы в нем не регистрируют.

```php
public function InstallDB(): bool
{
    Loader::includeModule($this->MODULE_ID);

    $connection = Application::getConnection();

    foreach ($this->getModels() as $model)
    {
        $tableName = $model['class']::getTableName();

        if ($connection->isTableExists($tableName))
        {
            continue;
        }

        $model['class']::getEntity()->createDbTable();

        foreach ($model['indexes'] ?? [] as $index)
        {
            $connection->createIndex(
                $tableName,
                $index['name'],
                $index['fields']
            );
        }
    }

    return true;
}
```

```php
protected function getModels(): array
{
    return [
        [
            'class' => Model\OrderTable::class,
            'indexes' => [
                [
                    'name' => 'idx_order_status',
                    'fields' => ['STATUS'],
                ],
            ],
        ],
    ];
}
```

Правила:

- таблицу создают только если `isTableExists()` вернул `false`;
- существующую таблицу не пересоздают;
- индексы создают после создания таблицы;
- удаление таблиц — в обратном порядке;
- `Option::delete()` выполняют при полном удалении данных;
- SQL-дампы для новых модулей не используют, таблицы создают через ORM.

```php
public function UnInstallDB(): bool
{
    Loader::includeModule($this->MODULE_ID);

    $connection = Application::getConnection();

    foreach (array_reverse($this->getModels()) as $model)
    {
        $tableName = $model['class']::getTableName();

        if ($connection->isTableExists($tableName))
        {
            $connection->dropTable($tableName);
        }
    }

    Option::delete($this->MODULE_ID);

    return true;
}
```

### HL-блоки

Для Highload-блока установка проверяет существование блока по `NAME`, создает блок, языковые названия и пользовательские поля. Повторная установка не создает дубликаты. Удаление блока выполняют только при `savedata != Y`.

## InstallEvents

События описывают списком и регистрируют/снимают одним и тем же списком.

```php
protected function getEventsList(): array
{
    return [
        [
            'main',
            'OnPageStart',
            $this->MODULE_ID,
            Handler::class,
            'handle',
        ],
    ];
}

public function InstallEvents(): void
{
    $manager = EventManager::getInstance();

    foreach ($this->getEventsList() as $event)
    {
        $manager->registerEventHandler(...$event);
    }
}
```

Повторная установка не должна создавать дубликаты: регистрацию и снятие выполняют по одному и тому же списку.

## InstallMailEvents и InstallMailEventsMessage

Почтовые шаблоны ставят через `EventTypeTable` и `CEventMessage`, удаляют по `EVENT_NAME`.

```php
public function InstallMailEvents(): void
{
    foreach ($this->getMailEventsList() as $event)
    {
        EventTypeTable::add($event);
    }
}

public function UnInstallMailEvents(): void
{
    $names = array_column($this->getMailEventsList(), 'EVENT_NAME');

    $query = EventTypeTable::getList([
        'filter' => ['=EVENT_NAME' => $names],
    ]);

    while ($item = $query->fetchObject())
    {
        $item->delete();
    }
}
```

Правила:

- перед добавлением проверяют существование `EVENT_NAME`;
- удаляют и типы событий, и сообщения;
- тексты шаблонов берут из языковых файлов.

## InstallUrlRule

Правила ЧПУ ставят через `UrlRewriter` для нужного сайта.

```php
public function InstallUrlRule(): void
{
    $lid = $this->getDefaultSite();

    foreach ($this->getUrlRuleList() as $rule)
    {
        UrlRewriter::add($lid, $rule);
    }
}
```

`UnInstallUrlRule()` удаляет по `CONDITION` и `PATH`.

## InstallUserGroups

Группы создают через `GroupTable` и удаляют по `STRING_ID`.

```php
public function InstallUserGroups(): void
{
    foreach ($this->getUserGroups() as $group)
    {
        GroupTable::add($group);
    }
}

public function UnInstallUserGroups(): void
{
    $ids = array_column($this->getUserGroups(), 'STRING_ID');

    $query = GroupTable::getList([
        'filter' => ['=STRING_ID' => $ids],
    ]);

    while ($group = $query->fetchObject())
    {
        $group->delete();
    }
}
```

Перед добавлением проверяют существование группы по `STRING_ID`, чтобы повторная установка не создавала дубликаты.

## InstallFiles

Установка файлов повторяет подход `vendor.currency` и `vendor.redirect`.

```php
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
```

Для тем и компонентов:

```php
CopyDirFiles(
    __DIR__ . '/themes',
    $_SERVER['DOCUMENT_ROOT'] . '/bitrix/themes',
    true,
    true
);

CopyDirFiles(
    __DIR__ . '/components',
    $_SERVER['DOCUMENT_ROOT'] . '/local/components',
    true,
    true
);
```

Правила:

- `install/admin` содержит готовые обертки для `/bitrix/admin`;
- `install/themes` копируют в `/bitrix/themes`;
- `install/components` копируют в `/local/components`;
- удаляют только точные файлы и каталоги;
- не удаляют родительский namespace `/local/components/vendor`;
- обертки не генерируют через `IO\File`.

### ❌ Генерация оберток через `IO\File`

**Почему плохо:** установщик создает код на лету, обертки сложно проверить и поддерживать.

**Как надо:** держать готовые обертки в `install/admin` и копировать через `CopyDirFiles`.

## Шаги установки и удаления

- `install/step.php` — результат установки;
- `install/unstep1.php` — вопрос о сохранении ORM-таблиц;
- `install/unstep2.php` — результат удаления.

В `unstep1.php`:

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

## Антипаттерны

### ❌ Таблица создается без проверки существования

**Почему плохо:** повторная установка падает на существующей таблице.

**Как надо:** `isTableExists()` и `continue`.

### ❌ События и агенты регистрируются в `InstallDB`

**Почему плохо:** установка становится неразделимой, удаление и повторная установка усложняются.

**Как надо:** отдельные `InstallEvents`, `InstallAgents`, `InstallMailEvents`.

### ❌ Удаление без вопроса о таблицах

**Почему плохо:** при удалении модуля безвозвратно теряются данные.

**Как надо:** при наличии сущностей — `unstep1.php` с `savedata` и вопросом «Оставлять ORM-таблицы?».

### ❌ Удаление всего namespace компонентов

**Почему плохо:** вместе с модулем удаляются компоненты других модулей.

**Как надо:** удалять только точный каталог компонента.

## Чек-лист

- [ ] Установка регистрирует модуль до `InstallDB`.
- [ ] Проверяются права и `check_bitrix_sessid()`.
- [ ] Установка обернута в `try/catch`.
- [ ] При ошибке модуль снимается с регистрации.
- [ ] `InstallDB` создает таблицы только при отсутствии.
- [ ] Индексы создаются после таблиц.
- [ ] Есть отдельные методы для событий, агентов, файлов, почты, URL и групп.
- [ ] Удаление идет в обратном порядке.
- [ ] При наличии сущностей удаление двухшаговое с `savedata`.
- [ ] Вопрос формы: «Оставлять ORM-таблицы?».
- [ ] Файлы устанавливаются через `CopyDirFiles`.
- [ ] Родительский namespace компонентов не удаляется.

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/module-settings.md — `.settings.php` и `Config`.
- @docs/modules/architecture/module-agents.md — агенты модуля.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/uninstall.md — удаление модуля.
- @docs/modules/architecture/files.md — структура файлов модуля.
