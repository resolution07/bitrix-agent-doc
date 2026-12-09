---
title: "PDF и JPG: асинхронное преобразование"
description: "Очередь documentgenerator_create, ожидание через событие, Push and Pull или повторную проверку, повторный запуск преобразования."
ai_summary: "getFile(true) ставит задачу в очередь documentgenerator_create и возвращает downloadUrl и pullTag. PDF и JPG появляются после обработки. Ждать можно событием onDocumentTransformationComplete, уведомлением pull или повторным getFile(false)."
tags: [bitrix, documentgenerator, transformer, pdf, jpg, pull]
---

# PDF и JPG: асинхронное преобразование

## Описание

Преобразование выполняет модуль Конвертер файлов `transformer`. Перед вызовом
подключите модули `documentgenerator` и `transformer`. Метод `getFile(true)`
сохраняет исходный файл и ставит задачу преобразования в асинхронную очередь
`documentgenerator_create`. Если PDF или JPG уже связан с документом, готовый
формат исключается из задания. Если оба файла существуют, новая задача не
создается.

Преобразование выполняется асинхронно, поэтому первый результат может содержать
`downloadUrl` и `pullTag`, но еще не содержать `pdfUrl` и `imageUrl`. Ссылки
появятся после того, как преобразователь создаст файлы и отправит результат
обратно.

Узнать о завершении можно тремя способами: обработать серверное событие
`documentgenerator:onDocumentTransformationComplete`, получить уведомление
Push and Pull или периодически проверять состояние документа. Выберите способ
в зависимости от того, где приложение продолжает работу.

Чтобы повторно запустить преобразование, загрузите сохраненный документ по
идентификатору и вызовите `getFile(true)`. Метод поставит в очередь только
отсутствующие форматы.

## Границы

- Покрывает: очередь `documentgenerator_create`, `pullTag`, событие `onDocumentTransformationComplete`, повторный запуск преобразования через `getFile(true)`.
- Не покрывает: получение исходного файла и форматы тел документов.
- Исходный файл — `@docs/modules/documentgenerator/files/get-file.md`; стоимость очереди — `@docs/modules/documentgenerator/performance/queue.md`.

## Как выбрать

- Приложение ждет на сервере — обработать событие `onDocumentTransformationComplete`.
- Приложение работает в браузере — ждать уведомление Push and Pull по `pullTag`.
- Событий нет — периодически вызывать `getFile(false)` и проверять `pdfUrl` и `imageUrl`.

## Параметры

- `getFile(true)` — сохранить файл и поставить преобразование.
- `pullTag` — тег вида `TRANSFORMDOCUMENT<идентификатор>`.
- `onDocumentTransformationComplete` — событие с `documentId` и `data`.
- `getFile(false)` — чтение состояния без новой задачи.
- `isTransformationError`, `transformationErrorMessage`, `transformationErrorCode` — признаки сбоя.

## Пример

```php
use Bitrix\DocumentGenerator\Document;
use Bitrix\Main\Event;

final class DocumentTransformationHandlers
{
    public static function onComplete(Event $event): void
    {
        $documentId = (int)$event->getParameter('documentId');
        $eventData = $event->getParameter('data');

        if ($documentId <= 0 || !is_array($eventData))
        {
            return;
        }

        $document = Document::loadById($documentId);

        if ($document === null)
        {
            return;
        }

        $result = $document->getFile(false);

        if (!$result->isSuccess())
        {
            return;
        }

        $fileData = $result->getData();

        if (empty($fileData['pdfUrl']) || empty($fileData['imageUrl']))
        {
            return;
        }

        // Продолжите сценарий приложения с готовыми PDF и JPG
    }
}
```

## Антипаттерны

### ❌ Ожидание `pdfUrl` сразу после `getFile(true)`
**Почему плохо:** задача только поставлена в очередь, преобразователь еще не создал файлы.
**Как надо:** дождаться события, уведомления `pull` или повторно вызвать `getFile(false)`.

### ❌ Повторная постановка задачи при каждом открытии страницы
**Почему плохо:** дублирующие задания нагружают очередь `transformer`.
**Как надо:** хранить признак ожидаемого преобразования по идентификатору документа и снимать его после завершения или ошибки.

### ❌ `update()` ради отсутствующего PDF
**Почему плохо:** метод заново обрабатывает тело и заменяет исходный файл.
**Как надо:** загрузить документ и вызвать `getFile(true)`, который добавит только недостающие форматы.

## Чек-лист

- [ ] `pdfUrl` и `imageUrl` читаются только после завершения преобразования?
- [ ] Модуль `transformer` подключен до вызова `getFile(true)`?
- [ ] Повторная постановка задачи не выполняется при каждом открытии страницы?
- [ ] Признак ожидаемого преобразования хранится по идентификатору документа?
- [ ] Для отсутствующего PDF вызывается `getFile(true)`, а не `update()`?

## Связанные разделы

- @docs/modules/documentgenerator/files/get-file.md — получение исходного файла.
- @docs/modules/documentgenerator/events/lifecycle-events.md — событие преобразования.
- @docs/modules/documentgenerator/documents/result-data.md — ключи результата.
- @docs/modules/documentgenerator/performance/queue.md — стоимость преобразования.
