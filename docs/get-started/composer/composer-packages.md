---
title: "Установка и обновление пакетов через Composer"
description: "Как добавить стороннюю библиотеку одной командой, использовать ее классы в коде Bitrix и обновлять пакеты с фиксацией версий в composer.lock."
ai_summary: "Пакеты устанавливают командой composer require vendor/package: она добавляет зависимость в composer.json, скачивает код в vendor/ и обновляет автозагрузчик. Обновление выполняют через composer update с фиксацией версий в composer.lock, который хранят в репозитории."
tags: [bitrix, composer, packages, phpword, lock-file]
---

# Установка и обновление пакетов через Composer

## Описание

После настройки подключения новые пакеты устанавливают одной командой. Например, чтобы генерировать Word-документы, установите пакет [phpoffice/phpword](https://packagist.org/packages/phpoffice/phpword):

```bash prompt="$"
$ composer require phpoffice/phpword
```

Команда добавит пакет в `composer.json`, скачает его в `vendor/` и обновит автозагрузчик. Классы пакета сразу доступны в коде.

Чтобы обновить пакет до свежей версии с учетом ограничений из `composer.json`, перейдите в директорию с `composer.json` и выполните `composer update <пакет>`.

Composer проверит совместимость версии PHP и пакетов и зафиксирует точные версии в файле `composer.lock`. Храните `composer.lock` в репозитории проекта, тогда на всех серверах будут одинаковые версии.

## Параметры

- `composer require <пакет>` — добавляет зависимость, скачивает пакет и обновляет автозагрузчик.
- `composer update <пакет>` — обновляет пакет в рамках ограничений `composer.json`.
- `composer.lock` — фиксирует точные версии; хранится в репозитории проекта.
- `vendor/` — папка с кодом установленных пакетов рядом с `composer.json`.

## Пример

```php
<?php
// Подключение верхней части сайта
require($_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php');


use PhpOffice\PhpWord\PhpWord;
use PhpOffice\PhpWord\IOFactory;

$phpWord = new PhpWord();
$section = $phpWord->addSection();
$section->addText('Документ создан в Bitrix Framework');

$writer = IOFactory::createWriter($phpWord, 'Word2007');
$writer->save($_SERVER['DOCUMENT_ROOT'] . '/upload/example.docx');

echo "Файл сохранен - <a href='/upload/example.docx' download>скачать</a>";

// подключение нижней части сайта
require($_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php');
```

## Антипаттерны

### ❌ `composer update` без пакета на рабочем сервере

**Почему плохо:** команда обновляет все зависимости сразу, версии могут разойтись с протестированными, а `composer.lock` изменится без проверки.

**Как надо:** обновлять конкретный пакет (`composer update vendor/package`) и хранить `composer.lock` в репозитории, чтобы на всех серверах были одинаковые версии.

### ❌ `composer.lock` в `.gitignore`

**Почему плохо:** на разных серверах установятся разные версии зависимостей, поведение кода станет непредсказуемым.

**Как надо:** коммитить `composer.lock` вместе с `composer.json`.

## Связанные разделы

- @docs/get-started/composer/composer-overview.md — назначение Composer.
- @docs/get-started/composer/composer-connect.md — настройка автозагрузчика в Bitrix.
