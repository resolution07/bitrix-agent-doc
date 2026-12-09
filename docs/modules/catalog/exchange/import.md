---
title: "Импорт каталога: шаблоны, профили и безопасность"
description: "Шаблон _run.php в catalog_import, обновление по XML_ID, профиль CCatalogImport::Add, PreGenerateImport и защита путей от пользовательских данных."
ai_summary: "Импорт выполняет PHP-шаблон из catalog_import с суффиксом _run.php: файл читают построчно, элемент ищут по XML_ID и обновляют или создают. Профиль создают CCatalogImport::Add и запускают PreGenerateImport; пути и FILE_NAME нельзя брать из запроса."
tags: [bitrix, catalog, import, profiles, security]
---

# Импорт каталога: шаблоны, профили и безопасность

## Описание

Импорт загружает данные из файла в каталог. Для запуска готовят рабочий
шаблон, передают путь к файлу через профиль и обрабатывают строки файла
в шаблоне.

**Шаблон.** Пользовательский шаблон импорта размещают
в `/bitrix/php_interface/include/catalog_import/`. Система предлагает файлы
с суффиксом `_run.php`; файл `_setup.php` с тем же именем считается мастером
импорта. Ключевые переменные: `$URL_DATA_FILE` — путь к файлу данных,
`$strImportErrorMessage` — текст ошибки импорта.

**Обработка строк.** В примере первое значение CSV попадает в `$xmlId`,
второе — в `$name`. Поле `XML_ID` используют как внешний идентификатор:
по нему ищут существующий элемент и обновляют его, а если элемент не найден —
создают новый. Чтобы элемент стал товаром каталога, добавляют товарные
параметры через `\Bitrix\Catalog\Model\Product::add()` или `update()`;
цены загружают методами `\Bitrix\Catalog\Model\Price`, остатки — API
складского учета.

**Профиль.** Создают через `CCatalogImport::Add()` с теми же параметрами,
что и экспорт: `FILE_NAME`, `NAME`, `SETUP_VARS`, `IN_MENU`, `IN_AGENT`,
`IN_CRON`, `DEFAULT_PROFILE`, `NEED_EDIT`. Запуск выполняет
`CCatalogImport::PreGenerateImport($profileId)`.

**Безопасность.** `PreGenerateExport()` и `PreGenerateImport()` выполняют
PHP-файл шаблона через `include`. Не передавайте в `FILE_NAME` данные
из запроса и не создавайте профиль для непроверенного файла. Пути к файлам
данных хранят в заранее выбранных каталогах, например `/upload/import/`.

## Границы

- Покрывает: шаблон `_run.php` в `catalog_import`, `$URL_DATA_FILE`, `$strImportErrorMessage`, поиск по `XML_ID`, профиль `CCatalogImport::Add()`, запуск `PreGenerateImport()`, защиту путей.
- Не покрывает: экспорт каталога и пакетную обработку больших файлов.
- Экспорт — `@docs/modules/catalog/exchange/export.md`; пакетная обработка — `@docs/modules/catalog/performance/queries.md`.

## Как выбрать

- Элемент с таким `XML_ID` найден — его обновляют.
- Элемент не найден — создают новый.

## Параметры

- `$URL_DATA_FILE` — путь к файлу импорта.
- `$strImportErrorMessage` — текст ошибки импорта.
- `CCatalogImport::Add()`: `FILE_NAME`, `NAME`, `SETUP_VARS`, флаги запуска.
- `PreGenerateImport($profileId)` — запуск профиля.
- `XML_ID` — внешний ключ для поиска элемента.

## Пример

```php
$importProfileId = \CCatalogImport::Add([
    'FILE_NAME'       => 'furniture_csv',
    'NAME'            => 'Импорт мебели из CSV',
    'IN_MENU'         => 'Y',
    'IN_AGENT'        => 'N',
    'IN_CRON'         => 'N',
    'DEFAULT_PROFILE' => 'N',
    'NEED_EDIT'       => 'N',
    'SETUP_VARS'      => http_build_query([
        'IBLOCK_ID' => $productIblockId,
        'URL_DATA_FILE' => '/upload/import/furniture.csv',
    ]),
]);
```

## Антипаттерны

### ❌ Имя шаблона из пользовательского запроса
**Почему плохо:** `include` выполнит произвольный PHP-файл — это прямая
уязвимость выполнения кода.
**Как надо:** хранить фиксированный список шаблонов проекта.

### ❌ Импорт без проверки пути файла
**Почему плохо:** можно прочитать произвольный файл на сервере.
**Как надо:** проверять префикс каталога и доступность файла для чтения.

### ❌ Импорт только карточек без товарных параметров
**Почему плохо:** элементы обновятся, но останутся карточками без цен
и остатков — каталог не изменится.
**Как надо:** в шаблоне вызывать `Model\Product` и `Model\Price`.

## Чек-лист

- [ ] Имя шаблона берется из фиксированного списка, а не из запроса?
- [ ] Путь в `$URL_DATA_FILE` проверен по префиксу разрешенного каталога?
- [ ] Перед созданием элемент ищется по `XML_ID`?
- [ ] После импорта карточки вызываются `Model\Product` и `Model\Price`?
- [ ] При ошибке устанавливается `$strImportErrorMessage`?

## Связанные разделы

- @docs/modules/catalog/exchange/export.md — экспорт каталога.
- @docs/modules/catalog/products/update-delete.md — обновление товара.
- @docs/modules/catalog/performance/queries.md — пакетная обработка.
