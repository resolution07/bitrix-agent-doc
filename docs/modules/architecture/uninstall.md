---
title: "Удаление модуля и сохранение данных"
description: "DoUninstall, UnRegisterModule, двухшаговое удаление с savedata при наличии ORM-сущностей, вопрос «Оставлять ORM-таблицы?» и обратный порядок удаления."
ai_summary: "Удаление запускает DoUninstall: снимает регистрацию и удаляет данные. Если модуль создает ORM-таблицы, удаление двухшаговое: unstep1.php спрашивает «Оставлять ORM-таблицы?», savedata=Y сохраняет таблицы, иначе UnInstallDB удаляет их. События, агенты и файлы удаляются в любом случае. Порядок удаления обратный установке."
tags: [bitrix, modules, uninstall, savedata, cmodule, orm]
---

# Удаление модуля и сохранение данных

## Описание

Чтобы удалить модуль, нажимают *Стереть* на странице *Установленные решения* и подтверждают действие. Система запускает `DoUninstall()`.

Метод:

- проверяет `check_bitrix_sessid()` и права администратора;
- удаляет почтовые шаблоны, URL-правила, группы, агентов, события и файлы;
- при подтверждении удаляет ORM-таблицы;
- снимает регистрацию через `ModuleManager::unRegisterModule()`.

## Границы

- Покрывает: `DoUninstall()` — снятие регистрации, удаление данных, двухшаговое удаление с `savedata` и вопрос «Оставлять ORM-таблицы?».
- Не покрывает: установку модуля и описание класса модуля.
- Установка — `@docs/modules/architecture/install.md`; класс модуля — `@docs/modules/architecture/description.md`.

## Как выбрать

- Модуль создает ORM-таблицы — двухшаговое удаление с `unstep1.php` и `savedata`.
- Сущностей нет — допустим одношаговый `unstep.php`.

## Двухшаговое удаление

Если модуль создает ORM-таблицы или другие сущности, удаление двухшаговое:

- `install/unstep1.php` — форма с вопросом **«Оставлять ORM-таблицы?»**;
- `install/index.php` — читает `savedata` и выполняет удаление;
- `install/unstep2.php` — экран результата.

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

    $this->UnInstallAgents();
    $this->UnInstallEvents();
    $this->UnInstallFiles();

    if ($request->get('savedata') !== 'Y')
    {
        $this->UnInstallDB();
    }

    ModuleManager::unRegisterModule($this->MODULE_ID);

    $APPLICATION->IncludeAdminFile(
        Loc::getMessage('VENDOR_MODULE_UNINSTALL_TITLE'),
        __DIR__ . '/unstep2.php'
    );
}
```

Если сущностей нет, допустим одношаговый `unstep.php`.

## Форма первого шага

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

## UnInstallDB

```php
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

    Option::delete($this->MODULE_ID);

    return true;
}
```

`savedata=Y` означает, что `UnInstallDB()` не вызывают. События, агенты и файлы удаляются в любом случае.

## Антипаттерны

### ❌ Удаление таблиц без вопроса

**Почему плохо:** данные теряются безвозвратно, хотя администратор мог хотеть их сохранить.

**Как надо:** при наличии ORM-сущностей — двухшаговое удаление с `savedata` и вопросом «Оставлять ORM-таблицы?».

### ❌ `savedata` отменяет удаление событий и файлов

**Почему плохо:** после удаления модуля остаются обработчики и админ-файлы, которые ссылаются на отсутствующий код.

**Как надо:** `savedata` сохраняет только таблицы. События, агенты и файлы удаляют всегда.

### ❌ Удаление всего namespace компонентов

**Почему плохо:** удаляются компоненты других модулей.

**Как надо:** удалять только точный каталог компонента.

### ❌ Удаление без проверки сессии

**Почему плохо:** удаление можно запустить поддельным запросом.

**Как надо:** `check_bitrix_sessid()` и проверка прав администратора.

## Чек-лист

- [ ] `check_bitrix_sessid()` и права проверяются перед удалением?
- [ ] При наличии ORM-сущностей есть вопрос «Оставлять ORM-таблицы?»?
- [ ] `savedata=Y` не отменяет удаление событий, агентов и файлов?
- [ ] Удаляется только каталог своего компонента, а не весь namespace?

## Связанные разделы

- @docs/modules/architecture/module-install-lifecycle.md — полный жизненный цикл установки и удаления.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/description.md — класс модуля.
- @docs/modules/architecture/module-conventions.md — общие правила модуля.
