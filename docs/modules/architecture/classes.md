---
title: "Классы модуля и автозагрузка"
description: "Автоподключение классов D7: namespace по идентификатору модуля, папка lib/, совпадение имени файла и класса, отсутствие include.php и ручных require."
ai_summary: "Система подключает классы D7 автоматически: namespace строится по идентификатору модуля (vendor.module → Vendor\\Module), папка lib/ соответствует корню namespace, имя файла совпадает с классом. Модуль подключают через Loader::includeModule. include.php для классов не нужен, ручной require запрещен."
tags: [bitrix, modules, classes, autoload, namespace, include]
---

# Классы модуля и автозагрузка

## Описание

Система подключает классы D7 автоматически при соблюдении соглашения.

1. **Идентификатор модуля.** Для `vendor.module` namespace — `Vendor\Module`. Для вложенного `vendor.module.part` — `Vendor\Module\Part`.
2. **Папка `lib/`.** Она соответствует корню namespace. `lib/Agent/RateAgent.php` содержит `Vendor\Module\Agent\RateAgent`.
3. **Имя файла и класса.** Имя файла совпадает с именем класса.
4. **Подключение модуля.** Перед использованием классов модуль подключают через `Loader::includeModule()`.

Модуль без точки ядро относит к namespace `Bitrix\<Name>`. Для собственного кода используют идентификатор с точкой.

## Границы

- Покрывает: автозагрузку классов D7 — namespace по идентификатору модуля, соответствие `lib/` корню namespace, имя файла равно имени класса, `Loader::includeModule`.
- Не покрывает: возвращаемые значения `Loader` и структуру файлов модуля.
- Подключение модуля — `@docs/modules/architecture/connect.md`; структура файлов — `@docs/modules/architecture/files.md`.

## Как выбрать

- Нужен класс — файл в `lib/` по namespace; нужен процедурный API или константы — `include.php`.
- Модуль необязателен — `Loader::includeModule()` с проверкой; без модуля сценарий бессмысленен — `requireModule()`.

## Пример

```php
<?php

namespace Vendor\Module\Service;

final class SyncService
{
}
```

Файл: `/local/modules/vendor.module/lib/Service/SyncService.php`.

```php
<?php

use Bitrix\Main\Loader;
use Vendor\Module\Service\SyncService;

if (Loader::includeModule('vendor.module'))
{
    $service = new SyncService();
}
```

Если без модуля нельзя продолжать:

```php
<?php

use Bitrix\Main\Loader;
use Vendor\Module\Service\SyncService;

Loader::requireModule('vendor.module');

$service = new SyncService();
```

## include.php

`include.php` для классов не создают. `Loader::includeModule()` регистрирует namespace и PSR-4-корень `lib/` автоматически.

`include.php` допустим только для:

- процедурного API;
- констант;
- особых случаев, которые нельзя оформить классом.

В нем не размещают бизнес-логику и не регистрируют карту классов, которые уже следуют namespace.

## Антипаттерны

### ❌ Namespace `Vendor\Module\Lib`

**Почему плохо:** `lib/` не входит в namespace, загрузчик построит неверный путь.

**Как надо:** `Vendor\Module\Service\SyncService` для файла `lib/Service/SyncService.php`.

### ❌ Файл `syncservice.php` с классом `SyncService`

**Почему плохо:** регистр не совпадает, на файловой системе с учетом регистра класс не найдется.

**Как надо:** имя файла точно как имя класса — `SyncService.php`.

### ❌ `include.php` с картой классов

**Почему плохо:** дублирует автозагрузку и ломается при переносе файлов.

**Как надо:** соблюдать namespace и подключать модуль.

### ❌ Ручной `require` классов

**Почему плохо:** обходит автозагрузку и кеш опкодов.

**Как надо:** `Loader::includeModule()` и FQCN.

### ❌ Несколько классов в одном файле

**Почему плохо:** автозагрузка сопоставляет имя класса с именем файла, второй класс не загрузится.

**Как надо:** один класс — один файл.

## Исключения и legacy

- `include.php` допустим только для процедурного API, констант и особых случаев. Карта классов и бизнес-логика в нем запрещены: автозагрузка уже работает по namespace.

## Чек-лист

- [ ] Namespace строится по идентификатору модуля без `lib`?
- [ ] Имя файла совпадает с именем класса, включая регистр?
- [ ] В файле объявлен один класс?
- [ ] Классы подключаются по FQCN после `Loader::includeModule()`?

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/files.md — структура файлов.
- @docs/modules/architecture/connect.md — подключение модуля.
- @docs/framework/autoloading/module-classes.md — соглашение `lib/` и namespace.
- @docs/framework/autoloading/include-module.md — `Loader::includeModule()`.
