---
title: "Структура файлов модуля"
description: "Каталоги admin, install, lang, lib и файлы include.php, options.php, default_option.php, prolog.php, а также классы классического ядра в /classes/."
ai_summary: "Модуль размещается в /bitrix/modules/ID_модуля/ или /local/modules/. Внутри: admin для админ-скриптов, install для установки и SQL, lang для языковых файлов, lib для классов D7, плюс include.php, options.php, default_option.php и prolog.php. Классическое ядро использует /classes/."
tags: [bitrix, modules, files, structure, install]
---

# Структура файлов модуля

## Описание

Стандартные модули располагаются в `/bitrix/modules/ID_модуля/`,
пользовательские модули обязательно размещать в `/local/modules/`.

Структура модуля:

- `/admin/` — файлы для административного раздела; `menu.php` задает пункты
  меню.
- `/install/` — файлы установки и удаления: `/admin/` (вспомогательные
  скрипты), `/js/`, `/db/` (SQL-скрипты для разных баз, например `/mysql/`
  или `/pgsql/`), `/images/`, `/components/`, `/panel/` (стили админ-панели),
  `index.php` (описание модуля), `version.php` (версия).
- `/lang/код_языка/` — языковые файлы.
- `/lib/` — классы ядра D7 ORM.
- `.settings.php` — настройки модуля.
- `include.php` — подключение основных классов и функций модуля.
- `default_option.php` — настройки модуля по умолчанию.
- `options.php` — страница настроек модуля.
- `prolog.php` — подключается в начале всех админских скриптов модуля.

В старых модулях, которые используют классы API классического ядра, может
быть папка `/classes/`: `/general/` — классы для любой базы данных,
`/mysql/`, `/mssql/`, `/oracle/`, `/pgsql/` — классы для конкретных СУБД.

Модуль может содержать классы классического ядра и D7 одновременно, но в новом
коде рекомендуется использовать только D7.

## Параметры

- `admin/menu.php` — пункты административного меню.
- `install/index.php`, `install/version.php` — описание и версия.
- `install/db/<type>/install.sql` — SQL установки.
- `lib/` — PSR-подобная структура классов D7.
- `default_option.php`, `options.php`, `prolog.php` — настройки и пролог.

## Пример

```text
/local/modules/company.module/
├── admin/
│   ├── menu.php
│   └── my_page.php
├── install/
│   ├── index.php
│   ├── version.php
│   └── db/mysql/install.sql
├── lang/
│   └── ru/
├── lib/
│   └── MyService.php
├── include.php
├── default_option.php
└── options.php
```

## Антипаттерны

### ❌ SQL-скрипты вне `/install/db/<type>/`
**Почему плохо:** установка не найдет файл для текущей СУБД, и таблицы
не создадутся.
**Как надо:** хранить скрипты в подпапке типа базы, например `mysql`.

### ❌ Бизнес-логика в `include.php`
**Почему плохо:** файл подключается целиком и выполняется при каждом
обращении, что замедляет систему и мешает автозагрузке.
**Как надо:** размещать классы в `/lib/` и подключать их через namespace.

### ❌ Админ-страница в `/admin/` без обертки
**Почему плохо:** файлы этой папки недоступны для прямого вызова
через браузер.
**Как надо:** создавать обертку в `/bitrix/admin/`.

## Связанные разделы

- @docs/modules/architecture/classes.md — классы и автозагрузка.
- @docs/modules/architecture/install.md — установка модуля.
- @docs/modules/architecture/admin-scripts.md — административные скрипты.
