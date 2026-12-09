---
title: "Обновление и актуализация документа"
description: "Document::loadById, update и actualize: когда менять значения, когда перечитывать данные провайдера и что происходит с PDF."
ai_summary: "loadById загружает сохраненный документ. update добавляет или заменяет дополнительные значения, actualize повторно получает данные провайдера с теми же значениями. Оба метода сохраняют идентификатор, заменяют исходный файл и сбрасывают PDF и изображение."
tags: [bitrix, documentgenerator, document, update, actualize, loadbyid]
---

# Обновление и актуализация документа

## Описание

Метод `Document::loadById(int $documentId)` возвращает сохраненный документ по
положительному идентификатору или `null`, если запись не найдена. Загруженный
объект содержит исходное значение провайдера, сохраненные дополнительные
значения и идентификаторы файлов. Перед обновлением задайте пользователя и
проверьте доступ к данным исходного объекта.

Выберите метод по источнику изменений:

- вызовите `update()`, чтобы добавить или заменить дополнительные значения;
- вызовите `actualize()`, если изменился исходный объект, а сохраненные
  дополнительные значения нужно использовать повторно.

Оба метода обновляют существующую запись и сохраняют идентификатор документа.
Первый вызов `getFile()` создает новую запись, поэтому не используйте его вместо
обновления сохраненного документа.

Обновление заменяет исходный файл и сбрасывает сохраненные идентификаторы PDF
и изображения. Если второй аргумент равен `true`, модуль повторно запускает
преобразование. Прямой вызов `actualize()` обрабатывает документ в текущем
запросе; класс `Document` не переводит его в фоновый режим.

## Границы

- Покрывает: `loadById()`, `update()`, `actualize()`, замену исходного файла и сброс `PDF_ID` и `IMAGE_ID`.
- Не покрывает: создание нового документа и повторный запуск после ошибки.
- Смежное — `@docs/modules/documentgenerator/documents/create-and-save.md`; `@docs/modules/documentgenerator/documents/errors.md`.

## Как выбрать

- Изменились только дополнительные значения — `update()`.
- Изменился исходный объект — `actualize()`.
- Нужны новые форматы — `getFile(true)`, он ставит недостающие.

## Параметры

- `update(array $values, bool $sendToTransformation = true, bool $skipTransformationError = false): Result`.
- `actualize(?int $userId = null, bool $sendToTransformation = true, bool $skipTransformationError = false): Result`.
- `$values` — значения, которые нужно добавить или заменить.
- `$userId` — попадает в `updatedBy`.
- `$sendToTransformation` — отправлять ли новый файл на преобразование.
- `$skipTransformationError` — исключать ли ошибку преобразования из результата.

## Пример

```php
use Bitrix\DocumentGenerator\Document;

$document = Document::loadById($documentId);

if ($document === null)
{
    throw new \RuntimeException('Документ не найден');
}

$document->setUserId($userId);

if (!$document->hasAccess())
{
    throw new \RuntimeException('Нет доступа к исходным данным');
}

$result = $document->update(
    [
        'DocumentTitle' => 'Исправленный акт за август',
        'ManagerComment' => 'Повторная отправка клиенту',
    ],
    false
);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

После успешного обновления ключ `id` должен совпасть с исходным,
`downloadUrl` — вести на новый файл, а `updateTime` — содержать время обновления.

## Антипаттерны

### ❌ `getFile()` вместо `update()` для сохраненного документа
**Почему плохо:** первый вызов создает новую запись и дубликат документа.
**Как надо:** загрузить документ через `loadById()` и вызвать `update()` или `actualize()`.

### ❌ Параллельная актуализация одного документа
**Почему плохо:** класс не устанавливает блокировку. Завершившийся позже процесс заменит результат предыдущего.
**Как надо:** координировать запуски средствами приложения.

## Чек-лист

- [ ] Документ загружен через `loadById()` и проверен на `null`?
- [ ] `hasAccess()` проверен до обновления?
- [ ] `update()` используется при изменении значений, `actualize()` — при изменении объекта?
- [ ] `id` после обновления совпадает с исходным?
- [ ] Параллельная актуализация одного документа исключена?

## Связанные разделы

- @docs/modules/documentgenerator/documents/create-and-save.md — создание документа.
- @docs/modules/documentgenerator/documents/errors.md — повторный запуск.
- @docs/modules/documentgenerator/performance/queue.md — массовая актуализация.
- @docs/modules/documentgenerator/files/pdf-jpg.md — повторное преобразование.
