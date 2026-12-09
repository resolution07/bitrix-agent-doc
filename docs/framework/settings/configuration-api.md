---
title: "API конфигурации: класс Configuration"
description: "Управление .settings.php через Bitrix\\Main\\Config\\Configuration: wnc, getValue, setValue, getInstance, add, addReadonly и saveConfiguration."
ai_summary: "Configuration::wnc() создает файл настроек и полностью перезаписывает существующий. getValue('cache') читает секцию, setValue() сохраняет, getInstance() дает объект для add() и addReadonly(). После add и addReadonly нужно вызывать saveConfiguration()."
tags: [bitrix, settings, configuration, api, save]
---

# API конфигурации: класс Configuration

## Описание

Управлять настройками через API можно с помощью класса `Bitrix\Main\Config\Configuration`.

Если файла `.settings.php` нет, создайте его методом `Configuration::wnc()`. Метод `wnc()` полностью перезаписывает существующий файл `.settings.php` и удаляет текущие настройки. Используйте его только при создании нового файла.

Статический метод `getValue($name)` возвращает значение указанной секции настроек. `$name` — название секции, например `'cache'`.

Статический метод `setValue($name, $value)` устанавливает значение секции и сохраняет его в конфигурационный файл. `$value` — массив с настройками.

Метод `getInstance()` возвращает объект класса `Configuration` для работы с несколькими настройками. `add($name, $value)` добавляет или меняет параметры секции. `addReadonly($name, $value)` добавляет секцию с параметром `'readonly' => true`.

Метод `saveConfiguration()` сохраняет все изменения из `add()` и `addReadonly()`. После `add()` или `addReadonly()` всегда вызывайте `saveConfiguration()`, иначе изменения не сохранятся.

Помните, что `readonly => true` защищает секцию от изменения через API. Если попытаться изменить такую секцию, изменение не применится, поэтому параметры соединения с базой и другие критичные настройки намеренно делают защищенными.

## Границы

- Покрывает: `Bitrix\Main\Config\Configuration` — `wnc()`, `getValue()`, `setValue()`, `getInstance()`, `add()`, `addReadonly()`, `saveConfiguration()`.
- Не покрывает: структуру и назначение секций `.settings.php`.
- Смежное — `@docs/framework/settings/settings-file.md`; `@docs/framework/settings/db-and-errors.md`.

## Как выбрать

- Файла `.settings.php` нет — создать через `wnc()`; файл существует — `setValue()` или `add()`.
- Меняется одна секция — `setValue()`; несколько — `getInstance()`, `add()` и `saveConfiguration()`.

## Параметры

- `wnc()` — создать файл настроек, перезаписывает существующий.
- `getValue($name)` — прочитать секцию.
- `setValue($name, $value)` — установить и сохранить секцию.
- `getInstance()` — объект для работы с несколькими секциями.
- `add($name, $value)` / `addReadonly($name, $value)` — добавить или изменить секцию.
- `saveConfiguration()` — сохранить изменения.

## Пример

```php
// Получить настройки кеширования
$cacheConfig = \Bitrix\Main\Config\Configuration::getValue('cache');
```

```php
// Установить и сохранить настройки для HTTP-клиента
\Bitrix\Main\Config\Configuration::setValue('http_client_options', [
    'value' => [
        'socketTimeout' => 60,
        'streamTimeout' => 90,
    ],
    'readonly' => false,
]);
```

```php
// Получить объект конфигурации
$config = \Bitrix\Main\Config\Configuration::getInstance();

// Изменить настройку
$config->add('exception_handling', [
    'value' => ['debug' => false],
    'readonly' => false,
]);

// Сохранить изменения
$config->saveConfiguration();
```

## Антипаттерны

### ❌ `wnc()` на существующем проекте
**Почему плохо:** метод полностью перезаписывает `.settings.php` и удаляет все настройки, включая соединения с базой.
**Как надо:** использовать `wnc()` только для создания нового файла, в остальных случаях — `setValue()` или `add()`.

### ❌ `add()` без `saveConfiguration()`
**Почему плохо:** изменения остаются только в памяти и теряются после запроса.
**Как надо:** всегда вызывать `saveConfiguration()` после изменения секций.

## Исключения и legacy

- `wnc()` на существующем проекте — не используйте: метод полностью перезаписывает `.settings.php` и удаляет соединения.

## Чек-лист

- [ ] `saveConfiguration()` вызван после каждого `add()` или `addReadonly()`?
- [ ] `wnc()` не вызывается на существующем проекте?
- [ ] Секция с `readonly => true` не изменяется через API?
- [ ] Изменяемая секция прочитана через `getValue()` перед правкой?

## Связанные разделы

- @docs/framework/settings/settings-file.md — структура файлов настроек.
- @docs/framework/settings/db-and-errors.md — секция `exception_handling`.
- @docs/framework/settings/cache-and-http.md — секция `cache`.
