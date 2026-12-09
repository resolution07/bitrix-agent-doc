---
title: "События жизненного цикла документа"
description: "onBeforeProcessDocument, onCreateDocument, onUpdateDocument, удаление, преобразование, дополнительные поля и публичный просмотр."
ai_summary: "События жизненного цикла уведомляют об операциях и не отменяют их. onBeforeProcessDocument позволяет добавить значения, onCreateDocument и onUpdateDocument приходят после сохранения файла, удаление идет через ORM-событие Model\\Document::OnBeforeDelete."
tags: [bitrix, documentgenerator, events, lifecycle, oncreatedocument, onbeforeprocessdocument]
---

# События жизненного цикла документа

## Описание

Модуль отправляет события при обработке, сохранении и удалении объектов.
Обработчики позволяют связать документ с объектом другого модуля, продолжить
сценарий после преобразования файла и очистить связанные данные.

| Задача | Событие | Результат обработчика |
|---|---|---|
| Изменить значения перед обработкой тела | `onBeforeProcessDocument` | Не используется |
| Связать новый документ с объектом | `onCreateDocument` | Не используется |
| Обновить связанную запись | `onUpdateDocument` | Не используется |
| Очистить связь перед удалением | `Model\Document::OnBeforeDelete` | Результат ORM-события |
| Очистить данные после удаления шаблона | `onDeleteTemplate` | Не используется |
| Продолжить после преобразования | `onDocumentTransformationComplete` | Не используется |
| Обработать дополнительные поля шаблона | `onModifyCustomFields` | Не используется |
| Зафиксировать открытие публичного документа | `onPublicView` | Не используется |

Модуль не отменяет уже выполненные действия, если обработчик завершился
с ошибкой. Возвращаемое значение обработчика также не отменяет создание,
обновление или другое действие с документом.

`onCreateDocument` и `onUpdateDocument` срабатывают только после успешного
сохранения тела и записи документа. События отправляются до вызова `getFile()`
в стандартной цепочке, поэтому обработчик не должен ожидать готовые PDF и JPG.
Для производных форматов используйте `onDocumentTransformationComplete`.

## Границы

- Покрывает: `onBeforeProcessDocument`, `onCreateDocument`, `onUpdateDocument`, `onDeleteTemplate`, `onDocumentTransformationComplete`, `onModifyCustomFields`, `onPublicView`.
- Не покрывает: события реестров классов и подмену драйвера.
- Смежное — `@docs/modules/documentgenerator/events/extension-events.md`; `@docs/modules/documentgenerator/documents/update-and-actualize.md`.

## Как выбрать

- Нужно изменить значения до обработки — `onBeforeProcessDocument`.
- Нужно связать сохраненный документ — `onCreateDocument` или `onUpdateDocument`.
- Нужны производные форматы — `onDocumentTransformationComplete`.
- Нужно очистить связь при удалении — `Model\Document::OnBeforeDelete`.

## Параметры

- `document` — объект `Bitrix\DocumentGenerator\Document`.
- `primary` — массив первичного ключа для ORM-события удаления, `ID` внутри.
- `templateId` — идентификатор удаленного шаблона.
- `documentId`, `data` — параметры события преобразования.
- `customFields` — массив дополнительных значений шаблона.
- `isFirstTime` — первый просмотр публичной ссылки.

## Пример

```php
use Bitrix\DocumentGenerator\Document;
use Bitrix\Main\Event;

final class DocumentGeneratorHandlers
{
    public static function onBeforeProcessDocument(Event $event): void
    {
        $document = $event->getParameter('document');

        if (!$document instanceof Document)
        {
            return;
        }

        $document->setValues([
            'INTEGRATION_STATUS' => 'Передан в обработку',
        ]);
    }
}
```

## Антипаттерны

### ❌ Повторная генерация из `onBeforeProcessDocument`
**Почему плохо:** `update()` или `actualize()` снова отправят то же событие и создадут рекурсию.
**Как надо:** добавить условие, которое остановит повторную обработку того же документа.

### ❌ Ожидание PDF в `onCreateDocument`
**Почему плохо:** событие приходит после сохранения исходного файла, но до готовности производных форматов.
**Как надо:** ждать `onDocumentTransformationComplete` и повторно проверять `getFile(false)`.

### ❌ Удаление файлов документа в обработчике `OnBeforeDelete`
**Почему плохо:** ORM-модель сама очищает публичную ссылку и связанные файлы. Повторное удаление нарушает жизненный цикл.
**Как надо:** удалять только данные собственного модуля.

## Чек-лист

- [ ] Обработчик не рассчитывает отменить уже выполненное действие?
- [ ] PDF и JPG ожидаются в `onDocumentTransformationComplete`, а не в `onCreateDocument`?
- [ ] `onBeforeProcessDocument` не запускает повторную генерацию?
- [ ] В `OnBeforeDelete` удаляются только данные своего модуля?
- [ ] Параметры события проверяются на тип до использования?

## Связанные разделы

- @docs/modules/documentgenerator/events/extension-events.md — реестры классов.
- @docs/modules/documentgenerator/documents/update-and-actualize.md — обновление.
- @docs/modules/documentgenerator/files/pdf-jpg.md — событие преобразования.
- @docs/framework/events/event-basics.md — общие правила событий.
