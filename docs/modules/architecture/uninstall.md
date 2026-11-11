---
title: "Удаление модуля и сохранение данных"
description: "DoUninstall, UnRegisterModule, пошаговое удаление с savedata, uninstall_step1/step2 и модули, которые нельзя удалить из системы."
ai_summary: "Удаление запускает DoUninstall: снимает регистрацию UnRegisterModule и при необходимости удаляет таблицы. Чтобы спросить администратора о сохранении данных, удаление разбивают на шаги с полем savedata=Y. Нельзя удалить main, fileman, ui и security."
tags: [bitrix, modules, uninstall, savedata, cmodule]
---

# Удаление модуля и сохранение данных

## Описание

Чтобы удалить модуль, нажимают *Стереть* на странице *Установленные решения*
и подтверждают действие. При удалении система запускает `DoUninstall()`.
Метод выполняет действия, описанные в классе: снятие регистрации через
`UnRegisterModule()` и удаление таблиц модуля, если нет подтверждения
о сохранении данных.

**Пошаговое удаление с сохранением данных.** Если нужно спросить
администратора, сохранять ли таблицы или другие данные, удаление разбивают
на шаги. Создают три файла: `/install/uninstall_step1.php` — форма с вопросом
о сохранении данных, `/install/index.php` — класс, который показывает форму,
читает `savedata` и выполняет удаление, `/install/uninstall_step2.php` —
экран результата.

На первом шаге `DoUninstall()` показывает форму. В форме передают скрытые поля
`uninstall=Y`, `step=2` и поле с флагом сохранения данных, например
`savedata=Y`. На втором шаге `DoUninstall()` получает значение `savedata`
из запроса и передает его в метод удаления базы данных. Если флаг
`savedata=Y` установлен, `UnInstallDB()` не удаляет таблицы; иначе данные
модуля удаляются.

Из системы нельзя удалить главный модуль `main`, управление структурой
`fileman`, UI-библиотеку `ui` и проактивную защиту `security`.

## Параметры

- `DoUninstall()` — точка входа удаления.
- `UnRegisterModule($MODULE_ID)` — снятие регистрации.
- `UnInstallDB()`, `UnInstallFiles()` — удаление данных и файлов.
- `uninstall=Y`, `step=2`, `savedata=Y` — служебные поля формы.
- `dropTable()` — удаление таблицы через подключение D7.

## Пример

```php
<?php
// Файл: /local/modules/company.module/install/uninstall_step1.php
?>
<form action="<?= $APPLICATION->GetCurPage() ?>">
    <?= bitrix_sessid_post() ?>
    <input type="hidden" name="lang" value="<?= LANG ?>">
    <input type="hidden" name="id" value="company.module">
    <input type="hidden" name="uninstall" value="Y">
    <input type="hidden" name="step" value="2">

    <p>Вы можете сохранить данные в таблицах базы данных:</p>
    <p>
        <input type="checkbox" name="savedata" id="savedata" value="Y" checked>
        <label for="savedata">Сохранить таблицы</label>
    </p>

    <input type="submit" name="inst" value="Удалить модуль">
</form>
```

```php
public function UnInstallDB(array $params = [])
{
    if (($params['savedata'] ?? 'N') === 'Y')
    {
        return true;
    }

    $connection = Application::getConnection();
    $connection->dropTable('company_module_item');

    return true;
}
```

## Антипаттерны

### ❌ Удаление таблиц без вопроса о сохранении данных
**Почему плохо:** администратор теряет данные модуля без возможности
их сохранить.
**Как надо:** использовать пошаговое удаление с полем `savedata`.

### ❌ `UnRegisterModule()` до удаления данных
**Почему плохо:** при ошибке удаления модуль уже снят с регистрации,
и повторный запуск удаления невозможен.
**Как надо:** сначала удалять данные и файлы, затем снимать регистрацию.

### ❌ Попытка удалить системный модуль
**Почему плохо:** `main`, `fileman`, `ui`, `security` защищены от удаления,
операция завершится ошибкой.
**Как надо:** учитывать ограничение в инструкциях и проверках.

## Связанные разделы

- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/description.md — класс модуля.
- @docs/modules/architecture/options.md — параметры модуля.
