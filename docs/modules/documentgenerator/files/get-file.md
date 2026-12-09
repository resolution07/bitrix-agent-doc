---
title: "Получение исходного файла документа"
description: "getFile для нового и сохраненного документа: параметры, ссылка downloadUrl, проверка результата и отличие от update."
ai_summary: "getFile обрабатывает и сохраняет новый документ, а у сохраненного возвращает данные существующего файла. Первый аргумент sendToTransformation управляет постановкой PDF и JPG. downloadUrl присутствует при успешном вызове, но не гарантирует чтение в следующем запросе."
tags: [bitrix, documentgenerator, getfile, downloadurl, document, files]
---

# Получение исходного файла документа

## Описание

Метод `Document::getFile(bool $sendToTransformation = true, bool $skipTransformationError = false): Result`
обрабатывает и сохраняет новый документ. У сохраненного документа метод
возвращает данные существующего файла и при необходимости запускает создание
недостающих производных форматов.

Чтобы сформировать только исходный файл, передайте `false` первым аргументом.
Перед вызовом подготовьте документ: загрузите шаблон, создайте объект `Document`,
задайте пользователя, проверьте доступ и обязательные поля.

Проверяйте `Result::isSuccess()` до чтения данных. Наличие объекта `Document`
не означает, что тело обработано и файл сохранен.

При успешном `getFile()` ключ `downloadUrl` присутствует всегда. Ссылка ведет
на маршрут скачивания документа, но ее наличие не подтверждает, что хранилище
сможет прочитать содержимое в следующем HTTP-запросе. Проверяйте сам ответ
скачивания при диагностике хранилища.

Ссылка учитывает реализацию хранилища. Не собирайте путь к файлу из `FILE_ID`
и не обращайтесь напрямую к таблице файлов модуля.

## Границы

- Покрывает: `Document::getFile()`, аргументы `$sendToTransformation` и `$skipTransformationError`, ключи `downloadUrl` и `id`.
- Не покрывает: асинхронное создание PDF и JPG, устройство хранилища файлов.
- Преобразование — `@docs/modules/documentgenerator/files/pdf-jpg.md`; хранилище — `@docs/modules/documentgenerator/files/storage.md`.

## Как выбрать

- Нужен только исходный файл — `getFile(false)`.
- Нужны PDF и JPG — `getFile(true)`.
- Ошибка преобразования не должна срывать результат — `$skipTransformationError = true`.

## Параметры

- `$sendToTransformation` — отправлять ли недостающие PDF и JPG на преобразование. По умолчанию `true`.
- `$skipTransformationError` — исключать ли ошибку преобразования из общего результата. По умолчанию `false`.
- `Result::isSuccess()` — статус операции.
- `Result::getData()['downloadUrl']` — ссылка на исходный файл.
- `Result::getData()['id']` — идентификатор документа.

## Пример

```php
$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$data = $result->getData();
$documentId = (int)($data['id'] ?? 0);
$downloadUrl = $data['downloadUrl'];

if ($documentId <= 0)
{
    throw new \RuntimeException('Исходный файл документа не сформирован');
}
```

```php
use Bitrix\DocumentGenerator\Document;

$document = Document::loadById($documentId);

if ($document === null)
{
    throw new \RuntimeException('Документ не найден');
}

$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$downloadUrl = $result->getData()['downloadUrl'];
```

## Антипаттерны

### ❌ Проверка только наличия `Document`
**Почему плохо:** объект создается в памяти, но файл формируется только при успешном `getFile()`.
**Как надо:** проверять `isSuccess()` и идентификатор в данных результата.

### ❌ Формирование ссылки вручную
**Почему плохо:** адрес зависит от хранилища и маршрута модуля. Ручная сборка обходит проверки доступа.
**Как надо:** использовать `downloadUrl` из успешного результата.

## Чек-лист

- [ ] `Result::isSuccess()` проверяется до чтения `downloadUrl`?
- [ ] Идентификатор документа из данных результата больше нуля?
- [ ] Ссылка берется из `downloadUrl`, а не собирается вручную из `FILE_ID`?
- [ ] Для документа, загруженного через `Document::loadById()`, обработан случай `null`?
- [ ] Первый аргумент `getFile()` соответствует нужде в PDF и JPG?

## Связанные разделы

- @docs/modules/documentgenerator/documents/result-data.md — полный набор ключей.
- @docs/modules/documentgenerator/files/storage.md — реализация хранилища.
- @docs/modules/documentgenerator/files/pdf-jpg.md — производные форматы.
- @docs/modules/documentgenerator/documents/errors.md — повторный запуск.
