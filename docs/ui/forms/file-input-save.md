---
title: "Сохранение файлов из формы FileInput"
description: "Обработка отправленной формы FileInput: поля значения, суффиксы _del и _descr, проверка tmp_name, CTempFile::GetAbsoluteRoot и CFile::SaveFile."
ai_summary: "Форма приносит значение файла, отметку удаления с суффиксом _del и описание с _descr. tmp_name содержит путь от временного каталога, а CFile::SaveFile требует полный путь. Путь обязательно проверяют через realpath и сравнение с корнем временного каталога."
tags: [bitrix, ui, file-input, php, security]
---

# Сохранение файлов из формы FileInput

## Описание

Отправленная форма приносит на сервер три вида полей: значение файла, отметку об удалении и описание. Класс подставляет суффикс перед первой квадратной скобкой имени: поле `DOCUMENT_FILE[n0]` дает `DOCUMENT_FILE_del[n0]` и `DOCUMENT_FILE_descr[n0]`.

Ключ `tmp_name` содержит путь от временного каталога загрузки, а метод `\CFile::SaveFile()` принимает полный путь на диске. Корень временного каталога возвращает метод `\CTempFile::GetAbsoluteRoot()`.

Статический метод `prepareFile()` для этого не подходит: он возвращает переданный массив без изменений и путь не преобразует. Собирайте полный путь и проверяйте его своим кодом.

Продукт очищает временный каталог по расписанию, поэтому сохраняйте файл в файловое хранилище в том же запросе, в котором обрабатываете форму.

## Параметры

- Имя поля файла — идентификатор сохраненного файла либо данные нового файла: массив с `name`, `type`, `tmp_name`, `size`, `error` при `uploadType: 'path'` или идентификатор загрузки при `hash`.
- Имя поля с суффиксом `_del` — значение `Y`, если пользователь удалил файл; прежнее значение приходит как обычно.
- Имя поля с суффиксом `_descr` — описание файла, если поле описания включено.
- `\CTempFile::GetAbsoluteRoot()` — корень временного каталога.
- `\CFile::SaveFile($file, 'main')` — сохранение файла в хранилище.
- `\CFile::Delete($id)` — удаление файла.

## Пример

```php
<?php

use Bitrix\Main\Context;

$request = Context::getCurrent()->getRequest();
$value = $request->getPost('DOCUMENT_FILE');
$fileId = 0;

if ($request->getPost('DOCUMENT_FILE_del') === 'Y')
{
    \CFile::Delete((int)$value);
}
elseif (is_array($value))
{
    $tempRoot = \CTempFile::GetAbsoluteRoot();
    $path = realpath($tempRoot . $value['tmp_name']);

    if ($path !== false && str_starts_with($path, $tempRoot . '/'))
    {
        $value['tmp_name'] = $path;
        $value['description'] = (string)$request->getPost('DOCUMENT_FILE_descr');
        $fileId = (int)\CFile::SaveFile($value, 'main');
    }
}
else
{
    $fileId = (int)$value;
}
```

## Антипаттерны

### ❌ Сохранение `tmp_name` без проверки пути
```php
// ПЛОХО
$value['tmp_name'] = \CTempFile::GetAbsoluteRoot() . $value['tmp_name'];
\CFile::SaveFile($value, 'main');
```
**Почему плохо:** `tmp_name` приходит из формы, то есть от браузера; подстановка `../` позволит сохранить произвольный файл с диска.
**Как надо:** разворачивать путь через `realpath()` и сравнивать с корнем временного каталога, как в примере.

### ❌ Использование `prepareFile()` для подготовки пути
```php
// ПЛОХО
$file = \CFile::prepareFile($value);
```
**Почему плохо:** метод возвращает массив без изменений и путь не преобразует, поэтому `SaveFile()` получит неполный путь.
**Как надо:** собирать полный путь самостоятельно и проверять его.

### ❌ Отложенное сохранение файла
```php
// ПЛОХО
// файл сохраняется агентом через час
```
**Почему плохо:** временный каталог очищается по расписанию, и файл к этому моменту может исчезнуть.
**Как надо:** сохранять файл в том же запросе, в котором обрабатывается форма.

## Связанные разделы

- @docs/ui/forms/file-input.md — вывод поля.
- @docs/ui/forms/file-input-sources.md — источники файлов.
- @docs/advanced/images/save-and-cleanup.md — сохранение и очистка изображений.
