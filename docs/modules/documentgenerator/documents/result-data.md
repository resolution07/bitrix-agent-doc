---
title: "Данные результата getFile"
description: "Ключи Result после сохранения документа: id, downloadUrl, pdfUrl, imageUrl, printUrl, pullTag и признаки ошибки преобразования."
ai_summary: "Результат getFile содержит id, downloadUrl, title, number, createTime, updateTime, авторов, value, values, isTransformationError, pullTag, pdfUrl, imageUrl, printUrl, transformationErrorMessage и transformationErrorCode. Проверяйте isSuccess до чтения данных."
tags: [bitrix, documentgenerator, result, getfile, downloadurl, pdfurl]
---

# Данные результата getFile

## Описание

После сохранения данные `Result` содержат сведения о документе и доступных
файлах. Проверяйте `Result::isSuccess()` до чтения данных. Метод `checkFields()`
находит пустые обязательные поля, но не проверяет обработку тела, запись
в хранилище и преобразование.

Наличие объекта `Document` не означает, что тело обработано и файл сохранен.
Ссылки на производные форматы могут отсутствовать без ошибки, пока выполняется
асинхронное преобразование.

## Границы

- Покрывает: ключи `Result` после `getFile()`: `id`, `downloadUrl`, `title`, `number`, `isTransformationError`, `pullTag`, `pdfUrl`, `imageUrl`, `printUrl`.
- Не покрывает: создание документа и разбор ошибок по этапам.
- Смежное — `@docs/modules/documentgenerator/documents/create-and-save.md`; `@docs/modules/documentgenerator/documents/errors.md`.

## Параметры

| Ключ | Тип | Описание |
|---|---|---|
| `id` | `int` | Идентификатор документа |
| `downloadUrl` | `Bitrix\Main\Web\Uri` | Ссылка на исходный файл |
| `title` | `string` | Название документа |
| `number` | `string` | Номер документа |
| `createTime` | `Bitrix\Main\Type\DateTime` | Дата и время создания |
| `updateTime` | `Bitrix\Main\Type\DateTime` | Дата и время последнего обновления |
| `createdBy` | `int` или `null` | Идентификатор создателя |
| `updatedBy` | `int` или `null` | Идентификатор обновившего |
| `value` | `mixed` | Исходное значение основного провайдера |
| `values` | `array` | Сохраненные дополнительные значения |
| `isTransformationError` | `bool` | Признак ошибки преобразования |
| `pullTag` | `string` | Тег уведомления, если работают `transformer` и `pull` |
| `pdfUrl` | `Bitrix\Main\Web\Uri` | Ссылка на PDF после создания |
| `imageUrl` | `Bitrix\Main\Web\Uri` | Ссылка на изображение после создания |
| `printUrl` | `Bitrix\Main\Web\Uri` | Ссылка на печать PDF |
| `transformationErrorMessage` | `string` | Сообщение об ошибке преобразования |
| `transformationErrorCode` | `mixed` | Код ошибки преобразования |

## Пример

```php
$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$data = $result->getData();
$documentId = (int)$data['id'];
$downloadUrl = (string)$data['downloadUrl'];
$pdfUrl = isset($data['pdfUrl']) ? (string)$data['pdfUrl'] : null;
```

Ссылки возвращаются как объекты `Bitrix\Main\Web\Uri`. При передаче
в строковый ответ приводите объект к строке на границе приложения.

## Антипаттерны

### ❌ Чтение `pdfUrl` без проверки `isTransformationError`
**Почему плохо:** отсутствие ссылки может означать как незавершенное преобразование, так и ошибку.
**Как надо:** сначала проверить признак ошибки, затем дождаться завершения задачи или повторить чтение.

### ❌ Сохранение `downloadUrl` как постоянного адреса
**Почему плохо:** реализация хранилища и параметры доступа могут измениться. Старый URL перестанет работать.
**Как надо:** повторно загружать документ и получать актуальные ссылки.

## Чек-лист

- [ ] `isSuccess()` проверен до чтения `getData()`?
- [ ] `downloadUrl` не сохраняется как постоянный адрес?
- [ ] `pdfUrl` читается с учетом `isTransformationError`?
- [ ] Значения `Uri` приводятся к строке на границе приложения?
- [ ] `checkFields()` не используется как проверка сохранения файла?

## Связанные разделы

- @docs/modules/documentgenerator/documents/create-and-save.md — создание документа.
- @docs/modules/documentgenerator/files/pdf-jpg.md — производные форматы.
- @docs/modules/documentgenerator/files/public-links.md — публичная ссылка.
- @docs/modules/documentgenerator/documents/errors.md — разбор ошибок.
