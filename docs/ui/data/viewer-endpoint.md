---
title: "Точка отдачи файла для ui.viewer"
description: "Подготовка отдачи файла просмотрщику: заголовки PreviewManager, CFile::viewByUser с массивом файла, BFile::createByFileId и showInline, проверка прав."
ai_summary: "Просмотрщик запрашивает по data-src служебные данные с заголовками BX-Viewer, BX-Viewer-image, BX-Viewer-src и другими. Отдавать файл нужно через CFile::viewByUser() с массивом данных файла или через BFile::createByFileId()->showInline(true). Права доступа проверяет точка отдачи, сам просмотрщик их не проверяет."
tags: [bitrix, ui, viewer, php, security, file]
---

# Точка отдачи файла для ui.viewer

## Описание

Просмотрщик обращается к адресу из `data-src` не только за содержимым файла. Сначала он запрашивает по этому адресу служебные данные: готовую разметку, уменьшенную копию изображения или состояние конвертации. Служебный запрос отличается заголовками, и разбирает его класс `\Bitrix\Main\UI\Viewer\PreviewManager`.

## Границы

- Покрывает: заголовки `BX-Viewer*`, `ibxPreview`, `ibxShowImage`, `PreviewManager`, `CFile::viewByUser()`, `BFile::createByFileId()`, проверку прав.
- Не покрывает: разметку ссылки, форматы и конвертацию.
- Смежное — `@docs/ui/data/viewer.md`; форматы — `@docs/ui/data/viewer-formats.md`.

## Как выбрать

- Обычный скрипт отдачи — `CFile::viewByUser()`; контроллер D7 — `BFile::createByFileId()->showInline(true)`.

## Параметры

| Заголовок или параметр | Что просит просмотрщик |
| --- | --- |
| `BX-Viewer` | Готовый HTML для показа файла и данные для плеера |
| `BX-Viewer-image` | Изображение, уменьшенное до размеров окна |
| `BX-Viewer-src` | Адрес исходной страницы для ссылок внутри ответа |
| `BX-Viewer-force-transformation` | Запуск конвертации заново |
| `BX-Viewer-check-transformation` | Проверка готовности конвертированной копии |
| `ibxPreview` | Содержимое конвертированной копии |
| `ibxShowImage` | Исходное изображение без уменьшения |

Разбирать заголовки самостоятельно не нужно: `PreviewManager` встроен в стандартную отдачу файла. Отдавайте файл методом `\CFile::viewByUser()` или объектом `\Bitrix\Main\Engine\Response\BFile`. Если обработчик читает файл с диска сам, служебный запрос до `PreviewManager` не дойдет и просмотрщик покажет ошибку.

`\CFile::viewByUser()` принимает массив данных файла и массив настроек: `cache_time` (по умолчанию `10800`), `force_download`, `attachment_name`, `content_type`. Передавайте именно массив данных файла: служебный запрос распознается по ключу `ID`, и с одним идентификатором проверка не пройдет.

`BFile::createByFileId($fileId)->showInline(true)` отдает файл для показа в браузере; без `showInline(true)` ответ уходит с заголовком на скачивание.

Права доступа просмотрщик не проверяет: он только запрашивает файл по адресу из разметки. Проверку выполняет точка отдачи.

## Пример

```php
<?php

require_once $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/main/include/prolog_before.php';

use Bitrix\Main\Context;

$fileId = (int)Context::getCurrent()->getRequest()->get('fileId');

// здесь проверяем, можно ли текущему пользователю смотреть этот файл

$file = \CFile::getFileArray($fileId);
if (!$file)
{
    \CHTTP::setStatus('404 Not Found');

    die();
}

\CFile::viewByUser($file, ['cache_time' => 0]);
```

```php
<?php

namespace Vendor\Catalog\Controller;

use Bitrix\Main\Engine\Controller;
use Bitrix\Main\Engine\Response\BFile;
use Bitrix\Main\Error;

class Document extends Controller
{
    public function viewAction(int $fileId): ?BFile
    {
        // проверяем права текущего пользователя кодом своего модуля
        if (!$this->isViewAllowed($fileId))
        {
            $this->addError(new Error('Access denied'));

            return null;
        }

        return BFile::createByFileId($fileId)->showInline(true);
    }
}
```

## Антипаттерны

### ❌ Самостоятельное чтение файла с диска
```php
// ПЛОХО: служебный запрос просмотрщика не обработается
readfile($_SERVER['DOCUMENT_ROOT'] . '/upload/file.pdf');
```
**Почему плохо:** обработчик обходит `PreviewManager`, поэтому запросы с `BX-Viewer` не получат служебных данных и просмотрщик покажет ошибку.
**Как надо:** отдавать файл через `\CFile::viewByUser()` или `BFile`.

### ❌ Идентификатор вместо массива файла
```php
// ПЛОХО: служебный запрос не распознается
\CFile::viewByUser($fileId, ['cache_time' => 0]);
```
**Почему плохо:** служебный запрос распознается по ключу `ID` в массиве данных файла; с одним идентификатором проверка не пройдет.
**Как надо:** передавать `\CFile::getFileArray($fileId)`.

### ❌ Отдача файла без проверки прав
```php
// ПЛОХО: любой пользователь получит файл по известному адресу
\CFile::viewByUser(\CFile::getFileArray($fileId), ['cache_time' => 0]);
```
**Почему плохо:** просмотрщик права не проверяет, а адрес из разметки доступен клиенту; без проверки в точке отдачи файл утекает.
**Как надо:** проверять права текущего пользователя до отдачи и возвращать ошибку или `404`.

## Чек-лист

- [ ] Файл отдается через `CFile::viewByUser()` или `BFile`, а не `readfile()`?
- [ ] В `viewByUser()` передается массив из `getFileArray()`, а не идентификатор?
- [ ] Права пользователя проверяются до отдачи файла?
- [ ] Для показа в браузере вызывается `showInline(true)`?
- [ ] Служебные заголовки `BX-Viewer*` не разбираются вручную?

## Связанные разделы

- @docs/ui/data/viewer.md — разметка ссылки и `ItemAttributes`.
- @docs/ui/data/viewer-formats.md — форматы и конвертация.
- @docs/ui/data/viewer-js.md — JavaScript API просмотрщика.
