---
title: "Просмотр файлов ui.viewer"
description: "Расширение ui.viewer: класс ItemAttributes, разметка ссылки data-viewer, data-viewer-type, data-src, заголовок и группа файлов."
ai_summary: "ui.viewer открывает файл поверх страницы и сам перехватывает клик по элементу с data-viewer. Разметку строит \\Bitrix\\Main\\UI\\Viewer\\ItemAttributes статическими методами buildByFileId, tryBuildByFileId, buildByFileData, buildAsUnknownType. Объект приводится к строке и получает data-viewer, data-viewer-type и data-src."
tags: [bitrix, ui, viewer, php, javascript, files]
---

# Просмотр файлов ui.viewer

## Описание

Расширение `ui.viewer` открывает файл поверх страницы: изображение, видео, аудио, PDF, текстовый файл или файл с кодом. Разработчик размечает ссылку на файл набором `data`-атрибутов, а расширение само перехватывает клик, определяет тип файла и показывает подходящий просмотрщик.

Используйте расширение, когда пользователь работает с файлами, которые уже лежат в файловом хранилище: вложения к записи, документы карточки, изображения галереи. Файл не нужно скачивать, чтобы посмотреть содержимое, а несколько файлов одной записи можно листать стрелками.

Серверную разметку строит класс `\Bitrix\Main\UI\Viewer\ItemAttributes` модуля `main`, интерфейс просмотра — JavaScript-расширение `ui.viewer` модуля `ui`.

```php
\Bitrix\Main\UI\Extension::load('ui.viewer');
```

При загрузке расширение подписывается на клик по документу и ищет атрибут `data-viewer` у элемента и семи его родителей. Просмотрщик всегда открывается в верхнем окне: из iframe расширение догружает себя в верхнее окно и передает управление ему.

## Границы

- Покрывает: расширение `ui.viewer`, `\Bitrix\Main\UI\Viewer\ItemAttributes` (`buildByFileId`, `tryBuildByFileId`, `buildByFileData`, `buildAsUnknownType`), атрибуты `data-viewer*`, `setTitle()`.
- Не покрывает: точку отдачи файла, группы и действия, форматы.
- Смежное — `@docs/ui/data/viewer-endpoint.md`; группы — `@docs/ui/data/viewer-groups-actions.md`.

## Как выбрать

- Файл мог быть удален — `tryBuildByFileId()`; файл точно существует — `buildByFileId()`.

## Параметры

| Метод `ItemAttributes` | Описание |
| --- | --- |
| `buildByFileId($fileId, $sourceUri)` | Читает данные файла по идентификатору; если файла нет, выбрасывает `ArgumentException` |
| `tryBuildByFileId($fileId, $sourceUri)` | То же, но для несуществующего файла возвращает тип `unknown` |
| `buildByFileData(array $fileData, $sourceUri)` | Берет готовый массив данных; без ключа `ID` выбрасывает `ArgumentException` |
| `tryBuildByFileData(array $fileData, $sourceUri)` | То же, но для пустого массива возвращает тип `unknown` |
| `buildAsUnknownType($sourceUri)` | Объект без данных файла: заглушка с кнопкой скачивания |

`$sourceUri` — адрес, по которому браузер получит файл; по нему же просмотрщик запрашивает служебные данные. Методы с приставкой `try` подходят там, где файл мог быть удален, а разметку нужно вывести в любом случае.

Объект приводится к строке и получает три атрибута: `data-viewer`, `data-viewer-type`, `data-src`. Тип определяется по `CONTENT_TYPE`, а если он не распознан — по расширению имени файла. У изображения меньше окна просмотра появляется `data-viewer-resized`.

## Пример

```php
<?php

use Bitrix\Main\UI\Extension;
use Bitrix\Main\UI\Viewer\ItemAttributes;

Extension::load('ui.viewer');

$attributes = ItemAttributes::tryBuildByFileId(2208, '/local/show-file.php?fileId=2208');
$attributes->setTitle('Спецификация оборудования.pdf');
?>

<a href="#" <?= $attributes ?>>Спецификация оборудования.pdf</a>
```

`setTitle()` задает заголовок в шапке просмотрщика и экранирует значение, поэтому `htmlspecialcharsbx()` заранее не нужен.

## Антипаттерны

### ❌ Размеченный элемент внутри ссылки target="_blank"
```html
<!-- ПЛОХО: просмотрщик не откроется -->
<a href="https://example.com" target="_blank">
    <span data-viewer data-src="/file.pdf">Файл</span>
</a>
```
**Почему плохо:** если размеченный элемент не ссылка и лежит внутри ссылки с `target="_blank"`, обработчик пропускает клик и оставляет переход по внешней ссылке.
**Как надо:** делать размеченным сам элемент ссылки или убирать `target="_blank"` у внешней ссылки.

### ❌ Источник файла на произвольный обработчик
```php
// ПЛОХО: служебный запрос не дойдет до PreviewManager
ItemAttributes::tryBuildByFileId($fileId, '/local/raw-file.php?id=' . $fileId);
```
**Почему плохо:** точка отдачи должна быть подготовлена: просмотрщик запрашивает по этому адресу не только содержимое, но и служебные данные.
**Как надо:** отдавать файл через `\CFile::viewByUser()` или `\Bitrix\Main\Engine\Response\BFile`.

### ❌ buildByFileId для файла, который мог быть удален
```php
// ПЛОХО: исключение сломает вывод списка
ItemAttributes::buildByFileId($fileId, $url);
```
**Почему плохо:** при отсутствии файла метод выбрасывает `ArgumentException`, и разметка не выведется.
**Как надо:** использовать `tryBuildByFileId()`, если файл мог быть удален.

## Чек-лист

- [ ] Для файла, который мог быть удален, используется метод с приставкой `try`?
- [ ] Размеченный элемент не вложен в ссылку с `target="_blank"`?
- [ ] `data-src` ведет на подготовленную точку отдачи?
- [ ] Заголовок задается `setTitle()`, без предварительного `htmlspecialcharsbx()`?
- [ ] Расширение подключено через `Extension::load('ui.viewer')`?

## Связанные разделы

- @docs/ui/data/viewer-endpoint.md — точка отдачи файла.
- @docs/ui/data/viewer-groups-actions.md — группы файлов и действия.
- @docs/ui/data/viewer-formats.md — форматы и конвертация.
