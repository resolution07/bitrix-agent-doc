---
title: "Параметры модуля и класс Option"
description: "default_option.php и options.php, получение, установка и удаление параметров через Bitrix\\Main\\Config\\Option, события OnAfterSetOption."
ai_summary: "Параметры модуля хранятся в базе, значения по умолчанию задает default_option.php, интерфейс — options.php. Читают Option::get, записывают Option::set с вызовом OnAfterSetOption, удаляют Option::delete по фильтру name и site_id."
tags: [bitrix, modules, options, config, settings]
---

# Параметры модуля и класс Option

## Описание

Параметры модулей система хранит в базе данных. Их можно задавать через
административный интерфейс или в коде.

**Файлы параметров.** `default_option.php` содержит значения по умолчанию:
система использует их, если параметр еще не сохранен в базе. `options.php`
создает интерфейс редактирования параметров в административной части; в нем
размещают HTML-форму и логику сохранения настроек.

**Получение.** Метод `\Bitrix\Main\Config\Option::get($moduleId, $name,
$default = "", $siteId = false)` возвращает значение параметра. `$moduleId` —
идентификатор модуля, `$name` — имя параметра, `$default` — значение, если
параметр не найден, `$siteId` — идентификатор сайта (если `false`,
используется текущий сайт).

**Установка.** `Option::set($moduleId, $name, $value = "", $siteId = "")`
обновляет существующий параметр или создает новый. После сохранения
вызываются события `OnAfterSetOption` и `OnAfterSetOption_[имя_параметра]`.
Если `$siteId` не указан, параметр считается общим для всех сайтов.

**Удаление.** `Option::delete($moduleId, array $filter = [])` удаляет параметр
по фильтру: `name` — имя параметра, `site_id` — идентификатор сайта (если
не указан, удаляются параметры для всех сайтов). Без фильтра удаляются все
параметры модуля.

## Параметры

- `Option::get($moduleId, $name, $default, $siteId)` — чтение.
- `Option::set($moduleId, $name, $value, $siteId)` — запись.
- `Option::delete($moduleId, ['name' => ..., 'site_id' => ...])` — удаление.
- `default_option.php` — значения по умолчанию.
- `options.php` — страница настроек.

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

## Связанные разделы

- @docs/modules/architecture/files.md — файлы модуля.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/interaction.md — обмен настройками.
