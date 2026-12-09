---
title: "Экспорт каталога: шаблоны и профили"
description: "Шаблон _run.php в catalog_export, переменные SETUP_FILE_NAME и strExportErrorMessage, профиль CCatalogExport::Add и запуск PreGenerateExport."
ai_summary: "Экспорт выполняет PHP-шаблон из /bitrix/php_interface/include/catalog_export/ с суффиксом _run.php. Профиль хранит FILE_NAME и SETUP_VARS, создается CCatalogExport::Add и запускается PreGenerateExport. Ошибку шаблон пишет в strExportErrorMessage."
tags: [bitrix, catalog, export, profiles, templates]
---

# Экспорт каталога: шаблоны и профили

## Описание

Экспорт выгружает данные каталога в файл. Для запуска готовят рабочий шаблон,
сохраняют настройки в профиле и вызывают профиль вручную, агентом или через
cron.

**Шаблон.** Пользовательский шаблон экспорта размещают
в `/bitrix/php_interface/include/catalog_export/`. Имя рабочего скрипта
заканчивается на `_run.php`; при запуске по профилю система подключает файл
с этим суффиксом. Файл `_setup.php` рядом с рабочим скриптом используют
для мастера настроек в административной части. Шаблон — обычный PHP-скрипт
без вывода на экран.

Ключевые переменные: `$SETUP_FILE_NAME` — путь к файлу данных (может быть
относительным или абсолютным, после экспорта система покажет полный путь);
`$strExportErrorMessage` — текст ошибки, при установке которого экспорт
считается неудачным.

**Профиль.** Создают через `CCatalogExport::Add()`: `FILE_NAME` — имя шаблона
без `_run.php`, `NAME`, `SETUP_VARS` — строка параметров в формате URL-запроса,
`IN_MENU`, `IN_AGENT`, `IN_CRON`, `DEFAULT_PROFILE`, `NEED_EDIT`. Если профиль
не помечен как `DEFAULT_PROFILE`, при запуске система передает параметры
из `SETUP_VARS` в шаблон как обычные PHP-переменные, например `$IBLOCK_ID`.

**Запуск.** `CCatalogExport::PreGenerateExport($profileId)` находит профиль,
подключает файл шаблона и обновляет дату последнего запуска. Метод возвращает
строку для запуска агента или `false`.

## Границы

- Покрывает: шаблон `_run.php` в `/bitrix/php_interface/include/catalog_export/`, переменные `$SETUP_FILE_NAME` и `$strExportErrorMessage`, профиль `CCatalogExport::Add()`, запуск `PreGenerateExport()`.
- Не покрывает: импорт каталога и подготовку товаров к выгрузке.
- Импорт — `@docs/modules/catalog/exchange/import.md`; большие выборки — `@docs/modules/catalog/performance/queries.md`.

## Параметры

- `FILE_NAME` — имя шаблона без суффикса `_run.php`.
- `SETUP_VARS` — параметры шаблона через `http_build_query()`.
- `IN_MENU`, `IN_AGENT`, `IN_CRON`, `DEFAULT_PROFILE`, `NEED_EDIT` — флаги.
- `$SETUP_FILE_NAME`, `$strExportErrorMessage` — переменные шаблона.

## Пример

```php
$setupVars = http_build_query([
    'IBLOCK_ID' => $productIblockId,
    'SETUP_FILE_NAME' => '/upload/export/furniture.csv',
]);

$exportProfileId = \CCatalogExport::Add([
    'FILE_NAME'       => 'furniture_csv',
    'NAME'            => 'Экспорт мебели в CSV',
    'IN_MENU'         => 'Y',
    'IN_AGENT'        => 'N',
    'IN_CRON'         => 'N',
    'DEFAULT_PROFILE' => 'N',
    'NEED_EDIT'       => 'N',
    'SETUP_VARS'      => $setupVars,
]);

if (!$exportProfileId)
{
    throw new \RuntimeException('Не удалось создать профиль экспорта');
}
```

## Антипаттерны

### ❌ `FILE_NAME` с суффиксом `_run.php`
**Почему плохо:** профиль не найдет шаблон, потому что имя хранится
без суффикса.
**Как надо:** передавать `furniture_csv` для файла `furniture_csv_run.php`.

### ❌ Путь к файлу за пределами разрешенного каталога
**Почему плохо:** шаблон может записать файл в неожиданное место или
перезаписать системный файл.
**Как надо:** хранить выгрузку в `/upload/export/` и проверять префикс пути.

### ❌ Молчаливое завершение при ошибке
**Почему плохо:** система считает экспорт успешным, хотя файл не создан.
**Как надо:** устанавливать `$strExportErrorMessage` при некорректных данных.

## Чек-лист

- [ ] `FILE_NAME` профиля задан без суффикса `_run.php`?
- [ ] Шаблон лежит в `/bitrix/php_interface/include/catalog_export/`?
- [ ] При ошибке устанавливается `$strExportErrorMessage`?
- [ ] Путь выгрузки ограничен каталогом `/upload/export/` и проверен по префиксу?
- [ ] Параметры профиля собраны через `http_build_query()`?

## Связанные разделы

- @docs/modules/catalog/exchange/import.md — импорт каталога.
- @docs/modules/catalog/products/simple-product.md — подготовка товаров.
- @docs/modules/catalog/performance/queries.md — большие выборки.
