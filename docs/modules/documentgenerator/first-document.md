---
title: "Первый документ: полный сценарий генерации"
description: "Пошаговый сценарий создания документа: загрузка шаблона, выбор провайдера, проверка доступа, значения полей и получение файла."
ai_summary: "Сценарий: подключить модуль, проверить isEnabled, загрузить Template::loadById, задать setSourceType, создать Document::createByTemplate, проверить hasAccess, передать значения, вызвать getFile(false) и прочитать downloadUrl."
tags: [bitrix, documentgenerator, document, example, getfile, template]
---

# Первый документ: полный сценарий генерации

## Описание

До запуска основного сценария определите шаблон и формат его тела, класс
провайдера данных, исходный объект, пользователя для проверки доступа, регион и
культуру, дополнительные значения и требуемый формат результата.

После генерации проверяйте результат каждой операции до обращения к файлу.
Ошибка может возникнуть при загрузке шаблона, получении исходных данных,
проверке обязательных полей, обработке тела, сохранении или преобразовании.

## Границы

- Покрывает: полный сценарий: `Template::loadById()`, `setSourceType()`, `Document::createByTemplate()`, `hasAccess()`, `setValues()`, `getFile(false)`.
- Не покрывает: детали создания и обновления документа, производные форматы.
- Смежное — `@docs/modules/documentgenerator/documents/create-and-save.md`; `@docs/modules/documentgenerator/files/pdf-jpg.md`.

## Как выбрать

- Нужен только исходный файл — `getFile(false)`.
- Нужны PDF и JPG — `getFile(true)` и ожидание события преобразования.
- Документ уже существует — `loadById()` и `update()` или `actualize()`, а не новый `createByTemplate()`.

## Параметры

- `$templateId` — идентификатор существующего шаблона.
- `$providerClass` — полное имя класса провайдера данных.
- `$sourceValue` — исходное значение в формате провайдера.
- `$userId` — идентификатор пользователя для проверки доступа.
- `$values` — дополнительные значения полей, например `['DocumentTitle' => 'Счет № 15']`.

## Пример

```php
use Bitrix\DocumentGenerator\Document;
use Bitrix\DocumentGenerator\Driver;
use Bitrix\DocumentGenerator\Template;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

if (!Driver::getInstance()->isEnabled())
{
    throw new \RuntimeException('Расширения PHP XML и ZIP недоступны');
}

// Загрузите шаблон и укажите провайдер данных
$template = Template::loadById($templateId);

if (!$template || $template->isDeleted())
{
    throw new \RuntimeException('Шаблон не найден');
}

$template->setSourceType($providerClass);

if (!$template->getSourceType())
{
    throw new \RuntimeException('Провайдер данных не поддерживается');
}

// Создайте документ для исходного объекта
$document = Document::createByTemplate($template, $sourceValue);

if (!$document)
{
    throw new \RuntimeException('Не удалось создать объект документа');
}

// Передайте пользователя и проверьте его доступ к исходным данным
$document->setUserId($userId);

if (!$document->hasAccess())
{
    throw new \RuntimeException('Нет доступа к исходным данным');
}

// Добавьте значения полей и сформируйте исходный файл без преобразования
$document->setValues($values);
$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

// Получите ссылку на сформированный файл
$fileData = $result->getData();
$downloadUrl = $fileData['downloadUrl'] ?? null;

if ((int)$document->FILE_ID <= 0 || !$downloadUrl)
{
    throw new \RuntimeException('Исходный файл не сформирован');
}
```

После успешного вызова массив результата содержит идентификатор документа и
ссылку `downloadUrl` на исходный файл.

## Антипаттерны

### ❌ Проверка доступа после `getFile()`
**Почему плохо:** файл уже сформирован и сохранен, данные прочитаны провайдером. Проверка теряет смысл.
**Как надо:** задать `setUserId()` и вызвать `hasAccess()` до чтения полей и генерации.

### ❌ Ожидание `pdfUrl` в первом результате
**Почему плохо:** преобразование асинхронное, ссылки появляются после задачи `transformer`.
**Как надо:** сначала получить исходный файл, затем дождаться события преобразования.

## Чек-лист

- [ ] `hasAccess()` вызван до чтения полей и `getFile()`?
- [ ] `setSourceType()` вызван и проверен через `getSourceType()`?
- [ ] Результат `getFile(false)` проверен через `isSuccess()`?
- [ ] `downloadUrl` извлечен из `getData()`, а не собран вручную?
- [ ] `pdfUrl` не ожидается в первом результате?

## Связанные разделы

- @docs/modules/documentgenerator/documents/create-and-save.md — детали создания.
- @docs/modules/documentgenerator/connection.md — проверки перед запуском.
- @docs/modules/documentgenerator/templates/placeholders.md — поля шаблона.
- @docs/modules/documentgenerator/files/pdf-jpg.md — производные форматы.
