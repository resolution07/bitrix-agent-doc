---
title: "Структура файлов модуля"
description: "Каталоги admin, install, lang, lib, файлы .settings.php, default_option.php, options.php, prolog.php. Автозагрузка классов без include.php."
ai_summary: "Модуль размещается в /bitrix/modules/ID_модуля/ или /local/modules/. Внутри: admin для админ-скриптов, install для установки и файлов, lang для языковых файлов, lib для классов D7. include.php для классов не нужен: namespace регистрируется автоматически. .settings.php хранит сервисы и статические настройки, default_option.php — значения по умолчанию, options.php — пользовательские настройки, prolog.php — ADMIN_MODULE_NAME."
tags: [bitrix, modules, files, structure, install, settings, namespace]
---

# Структура файлов модуля

## Описание

Стандартные модули располагаются в `/bitrix/modules/ID_модуля/`, пользовательские модули обязательно размещать в `/local/modules/`.

Структура модуля:

- `/admin/` — файлы для административного раздела; `menu.php` задает пункты меню.
- `/install/` — файлы установки и удаления:
  - `/admin/` — готовые обертки для `/bitrix/admin`;
  - `/themes/` — иконки и стили админки;
  - `/components/` — компоненты модуля;
  - `index.php` — класс установщика;
  - `version.php` — версия;
  - `step.php`, `unstep1.php`, `unstep2.php` — шаги установки и удаления.
- `/lang/код_языка/` — языковые файлы, повторяющие структуру исходных файлов.
- `/lib/` — классы D7 с namespace.
- `.settings.php` — сервисы и статические настройки.
- `default_option.php` — значения по умолчанию для `Option`.
- `options.php` — пользовательские настройки.
- `prolog.php` — `ADMIN_MODULE_NAME` для админ-скриптов.

`include.php` для классов не создают. Он нужен только для процедурного API, констант или особых случаев.

## Границы

- Покрывает: каталоги и файлы модуля — `admin`, `install`, `lang`, `lib`, `.settings.php`, `default_option.php`, `options.php`, `prolog.php`.
- Не покрывает: автозагрузку классов и жизненный цикл установки.
- Автозагрузка — `@docs/modules/architecture/classes.md`; установка — `@docs/modules/architecture/module-install-lifecycle.md`.

## Как выбрать

- Нужны таблицы модуля — ORM `*Table::getEntity()->createDbTable()`; SQL-скрипты не используют.
- Нужна админ-страница — обертка в `install/admin` и копирование в `/bitrix/admin` через `CopyDirFiles`.

## Параметры

- `admin/menu.php` — пункты административного меню.
- `install/index.php`, `install/version.php` — описание и версия.
- `install/admin/` — обертки для `/bitrix/admin`.
- `install/themes/` — темы и иконки.
- `install/components/` — компоненты модуля.
- `lib/` — PSR-4-структура классов D7.
- `.settings.php` — сервисы и статические настройки.
- `default_option.php`, `options.php` — настройки.
- `prolog.php` — пролог админ-скриптов.

## Пример

```text
/local/modules/vendor.module/
├── admin/
│   ├── menu.php
│   └── module_page.php
├── install/
│   ├── admin/
│   │   └── vendor_module_page.php
│   ├── themes/
│   ├── components/
│   ├── index.php
│   ├── version.php
│   ├── step.php
│   ├── unstep1.php
│   └── unstep2.php
├── lang/
│   └── ru/
│       ├── install/
│       ├── admin/
│       └── options.php
├── lib/
│   ├── Config.php
│   └── Agent/
│       └── RateAgent.php
├── .settings.php
├── default_option.php
├── options.php
└── prolog.php
```

**Файл с версией.** Версия хранится только в `install/version.php`.

```php
<?php

$arModuleVersion = [
    'VERSION' => '1.0.0',
    'VERSION_DATE' => '2026-01-01 12:00:00',
];
```

**Файл с базовой конфигурацией.** `.settings.php` содержит сервисы и статические настройки, пользовательские настройки в нем не хранят.

```php
<?php

return [
    'services' => [
        'value' => [
            Vendor\Module\Service\SyncService::class => [
                'constructor' => static fn() => new Vendor\Module\Service\SyncService(),
            ],
        ],
        'readonly' => true,
    ],
];
```

**Значения по умолчанию.** `default_option.php` задает значения для `Option`.

```php
<?php

$vendor_module_default_option = [
    'AGENT_ENABLED' => 'Y',
];
```

**Языковой файл.** `/lang/ru/install/index.php` содержит переводы для `/install/index.php`.

```php
<?php

$MESS['VENDOR_MODULE_MODULE_NAME'] = 'Мой модуль';
$MESS['VENDOR_MODULE_MODULE_DESCRIPTION'] = 'Описание модуля.';
```

## Антипаттерны

### ❌ `include.php` для классов

**Почему плохо:** автозагрузка уже работает по namespace, а ручная карта классов дублирует ее и ломается при переносе файлов.

**Как надо:** соблюдать namespace и подключать модуль через `Loader::includeModule()`.

### ❌ Бизнес-логика в `include.php`

**Почему плохо:** файл выполняется при каждом подключении модуля и мешает автозагрузке.

**Как надо:** размещать классы в `/lib/`.

### ❌ SQL-скрипты вне ORM

**Почему плохо:** схема расходится с ORM-моделями, а установка зависит от типа СУБД.

**Как надо:** создавать таблицы через `*Table::getEntity()->createDbTable()` и индексы через connection.

### ❌ Админ-страница в `/admin/` без обертки

**Почему плохо:** файлы этой папки недоступны для прямого вызова через браузер.

**Как надо:** создавать готовую обертку в `install/admin` и копировать ее в `/bitrix/admin` через `CopyDirFiles`.

### ❌ Пользовательские настройки в `.settings.php`

**Почему плохо:** администратор не сможет изменить значение через `options.php`.

**Как надо:** пользовательские настройки — в `Option`, статические — в `.settings.php`.

### ❌ Языковой файл по другому пути

**Почему плохо:** модуль не получит название и описание.

**Как надо:** повторять структуру исходных PHP-файлов внутри `lang/<код_языка>/`.

### ❌ Версия модуля `0.0.0`

**Почему плохо:** версия не может быть равна нулю, модуль не установится корректно.

**Как надо:** указывать реальную версию и дату в `VERSION_DATE`.

## Исключения и legacy

- `include.php` для классов не создают: он допустим только для процедурного API, констант и особых случаев, иначе дублирует автозагрузку.

## Чек-лист

- [ ] Пользовательский модуль размещен в `/local/modules/`?
- [ ] `include.php` не содержит бизнес-логику и карту классов?
- [ ] Схема таблиц создается через ORM, а не SQL-скриптами?
- [ ] Админ-страница имеет обертку в `install/admin`?
- [ ] Пользовательские настройки не попали в `.settings.php`?
- [ ] Версия задана в `install/version.php` и не равна `0.0.0`?

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/classes.md — классы и автозагрузка.
- @docs/modules/architecture/module-settings.md — `.settings.php` и `Config`.
- @docs/modules/architecture/module-install-lifecycle.md — установка модуля.
- @docs/modules/architecture/admin-scripts.md — административные скрипты.
