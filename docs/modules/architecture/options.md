---
title: "Параметры модуля и класс Option"
description: "default_option.php и options.php, получение, установка и удаление параметров через Bitrix\\Main\\Config\\Option, отличие пользовательских настроек от .settings.php и чтение через Config."
ai_summary: "Параметры модуля хранятся в базе, значения по умолчанию задает default_option.php, интерфейс — options.php. Пользовательские значения читают и пишут через Option, а бизнес-код обращается к ним через lib/Config.php. Статические настройки, которые не меняются из админки, лежат в .settings.php. Удаляют Option::delete по фильтру name или полностью."
tags: [bitrix, modules, options, config, settings, default-option]
---

# Параметры модуля и класс Option

## Описание

Параметры модулей система хранит в базе данных. Их можно задавать через административный интерфейс или в коде.

**Файлы параметров.** `default_option.php` содержит значения по умолчанию: система использует их, если параметр еще не сохранен в базе. `options.php` создает интерфейс редактирования параметров в административной части; в нем размещают HTML-форму и логику сохранения настроек.

**Отличие от `.settings.php`.** В `Option` хранят пользовательские настройки, которые меняются из админки. Статические настройки, сервисы и провайдеры, которые не должны меняться через `options.php`, лежат в `.settings.php`. Подробнее — в статье `@docs/modules/architecture/module-settings.md`.

**Config.** Бизнес-код не вызывает `Option::get()` напрямую. Все чтения параметров и служебные записи статусов проходят через `lib/Config.php`.

**Получение.** Метод `\Bitrix\Main\Config\Option::get($moduleId, $name, $default = "", $siteId = false)` возвращает значение параметра. `$moduleId` — идентификатор модуля, `$name` — имя параметра, `$default` — значение, если параметр не найден, `$siteId` — идентификатор сайта (если `false`, используется текущий сайт).

**Установка.** `Option::set($moduleId, $name, $value = "", $siteId = "")` обновляет существующий параметр или создает новый. После сохранения вызываются события `OnAfterSetOption` и `OnAfterSetOption_[имя_параметра]`. Если `$siteId` не указан, параметр считается общим для всех сайтов.

**Удаление.** `Option::delete($moduleId, array $filter = [])` удаляет параметр по фильтру: `name` — имя параметра, `site_id` — идентификатор сайта (если не указан, удаляются параметры для всех сайтов). Без фильтра удаляются все параметры модуля.

## Границы

- Покрывает: параметры модуля в базе — `Option::get()`, `Option::set()`, `Option::delete()`, `default_option.php`, `options.php` и чтение через `Config`.
- Не покрывает: статические настройки в `.settings.php` и обмен настройками между модулями.
- Настройки модуля — `@docs/modules/architecture/module-settings.md`; взаимодействие — `@docs/modules/architecture/interaction.md`.

## Как выбрать

- Настройка общая для всех сайтов — не передавать `$siteId` в `Option::set()`.
- Нужно удалить один параметр — `Option::delete()` с фильтром `name`, а не все параметры модуля.

## Параметры

- `Option::get($moduleId, $name, $default, $siteId)` — чтение.
- `Option::set($moduleId, $name, $value, $siteId)` — запись.
- `Option::delete($moduleId, ['name' => ..., 'site_id' => ...])` — удаление.
- `default_option.php` — значения по умолчанию.
- `options.php` — страница настроек.
- `lib/Config.php` — единая точка чтения параметров.

## Пример

```php
$apiKey = \Bitrix\Main\Config\Option::get('my.module', 'api_key', 'default_value');
```

```php
\Bitrix\Main\Config\Option::set('my.module', 'api_key', 'new_secret_key');
\Bitrix\Main\Config\Option::set('my.module', 'cache_time', 3600, 's1'); // Для конкретного сайта
```

```php
// Удалить конкретный параметр для всех сайтов
\Bitrix\Main\Config\Option::delete('my.module', ['name' => 'api_key']);

// Удалить все параметры модуля
\Bitrix\Main\Config\Option::delete('my.module');
```

## Антипаттерны

### ❌ Хранение настроек в константах или файлах
**Почему плохо:** администратор не может изменить значение без доступа
к коду, а многосайтовость не поддерживается.
**Как надо:** `Option::get()` и `Option::set()` с записью в базу.

### ❌ `Option::set()` с `$siteId` для общих настроек
**Почему плохо:** параметр станет сайтовым и перестанет читаться там,
где сайт не передан.
**Как надо:** не указывать `$siteId`, если настройка общая.

### ❌ `Option::delete('my.module')` без подтверждения
**Почему плохо:** удаляются все параметры модуля, включая ключи интеграций
и идентификаторы инфоблоков.
**Как надо:** удалять по явному фильтру `name`.

## Чек-лист

- [ ] Общая настройка записана без `$siteId`?
- [ ] Параметр удаляется по фильтру `name`, а не целиком?
- [ ] Бизнес-код читает настройку через `Config`, а не `Option::get()`?
- [ ] Статические настройки не хранятся в `Option`?

## Связанные разделы

- @docs/modules/architecture/module-settings.md — `.settings.php`, `Config`, `options.php`.
- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/files.md — файлы модуля.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/interaction.md — обмен настройками.
