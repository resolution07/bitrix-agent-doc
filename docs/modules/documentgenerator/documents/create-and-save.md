---
title: "Создание и сохранение документа"
description: "Document::createByTemplate, проверка доступа и обязательных полей, getFile и четыре шага сохранения документа."
ai_summary: "createByTemplate создает объект Document в памяти и не сохраняет файл. Далее задают пользователя, проверяют hasAccess и checkFields, затем вызывают getFile(false). Файл и запись сохраняются последовательно, результат нужно проверять."
tags: [bitrix, documentgenerator, document, create, getfile, save]
---

# Создание и сохранение документа

## Описание

Класс `Bitrix\DocumentGenerator\Document` создает файл по шаблону и данным
исходного объекта. Документ проходит несколько состояний: шаблон и исходный
объект, объект `Document` без идентификатора, проверка полей и обработка тела,
сохраненный документ и исходный файл, преобразованные файлы.

До создания документа подготовьте существующий шаблон с телом и классом
основного провайдера, исходное значение в формате провайдера, идентификатор
пользователя, дополнительные значения и требуемый формат результата.

Метод `createByTemplate()` создает объект `Document` в памяти. Метод не сохраняет
документ и не формирует файл. После создания задайте пользователя и проверьте
доступ методом `hasAccess()`. Затем передайте дополнительные значения, проверьте
обязательные поля и вызовите `getFile(false)`.

Метод `getFile()` обрабатывает и сохраняет документ. Файл и запись документа
сохраняются последовательно, а не как одно неделимое действие. Если сохранить
запись не удалось, модуль не удаляет уже созданный файл автоматически.

## Границы

- Покрывает: `createByTemplate()`, `setUserId()`, `hasAccess()`, `checkFields()`, `getFile(false)` и последовательное сохранение файла и записи.
- Не покрывает: ключи результата и повторный запуск после ошибки.
- Смежное — `@docs/modules/documentgenerator/documents/result-data.md`; `@docs/modules/documentgenerator/documents/errors.md`.

## Как выбрать

- Документ новый — `createByTemplate()` и `getFile(false)`.
- Документ уже сохранен — `loadById()` и `update()` или `actualize()`.
- Нужны PDF и JPG — `getFile(true)`.

## Параметры

- `createByTemplate(Template $template, $value, array $data = []): ?Document`.
- `$template` — шаблон с телом и классом основного провайдера.
- `$value` — исходное значение в формате провайдера.
- `$data` — начальные данные документа, по умолчанию пустой массив.
- `setUserId(?int $userId)` — пользователь для проверки доступа.
- `hasAccess(?int $userId = null): bool` — доступ к данным основного провайдера.
- `getFile(bool $sendToTransformation = true, bool $skipTransformationError = false): Result`.

## Пример

```php
use Bitrix\DocumentGenerator\Document;
use Bitrix\DocumentGenerator\Template;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

$template = Template::loadById($templateId);

if (!$template || $template->isDeleted())
{
    throw new \RuntimeException('Шаблон не найден');
}

$template->setSourceType($providerClass);
$document = Document::createByTemplate($template, $sourceValue);

if ($document === null)
{
    throw new \RuntimeException('Не удалось создать объект документа');
}

$document->setUserId($userId);

if (!$document->hasAccess())
{
    throw new \RuntimeException('Нет доступа к исходным данным');
}

$document->setValues([
    'DocumentTitle' => 'Счет для клиента',
    'Comment' => 'Оплатить в течение пяти рабочих дней',
]);

$emptyRequiredFields = $document->checkFields();

if ($emptyRequiredFields !== [])
{
    throw new \RuntimeException(
        'Не заполнены обязательные поля: '
        . implode(', ', array_keys($emptyRequiredFields))
    );
}

$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$documentData = $result->getData();
$documentId = (int)$documentData['id'];
$downloadUrl = $documentData['downloadUrl'];
```

## Антипаттерны

### ❌ Проверка только `hasAccess()` без разрешения модуля
**Почему плохо:** доступ к исходным данным не дает права создавать документы. Проверка прав модуля остается на приложении.
**Как надо:** до работы с `Document` проверить разрешение на операцию средствами модуля интеграции.

### ❌ Игнорирование `Result` после `getFile()`
**Почему плохо:** файл мог не создаться, а запись документа могла не сохраниться. Ошибка проявится при скачивании.
**Как надо:** проверять `isSuccess()` и `getErrorMessages()` перед чтением данных результата.

## Чек-лист

- [ ] `hasAccess()` вызван до `checkFields()` и `getFile()`?
- [ ] `createByTemplate()` проверен на `null`?
- [ ] `getFile(false)` вызван без преобразования, если нужен исходный файл?
- [ ] Результат `getFile()` проверен через `isSuccess()`?
- [ ] `id` и `downloadUrl` взяты из `getData()`?

## Связанные разделы

- @docs/modules/documentgenerator/documents/result-data.md — ключи результата.
- @docs/modules/documentgenerator/templates/empty-required.md — `checkFields()`.
- @docs/modules/documentgenerator/documents/errors.md — обработка ошибок.
- @docs/modules/documentgenerator/permissions/documents.md — безопасная генерация.
