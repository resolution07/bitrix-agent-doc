---
title: "Публичные ссылки на документ"
description: "enablePublicUrl и getPublicUrl: включение, проверка и отключение доступа без авторизации, правила безопасности."
ai_summary: "enablePublicUrl включает или отключает публичную ссылку, getPublicUrl возвращает URL или null. Методы не проверяют права пользователя, поэтому доступ проверяют до вызова. Ссылку нельзя логировать и собирать вручную, после сценария её отключают."
tags: [bitrix, documentgenerator, publicurl, security, links, document]
---

# Публичные ссылки на документ

## Описание

Публичная ссылка позволяет открыть документ без авторизации в продукте.
Включайте ее только для документов, которые разрешено передавать внешнему
получателю. Для управления ссылкой используйте два метода:
`enablePublicUrl(bool $status = true): Result` и
`getPublicUrl(bool $absolute = true): ?Uri`.

Перед включением публичного доступа проверьте право пользователя на исходный
объект и операцию публикации, убедитесь, что документ сформирован и содержит
актуальные данные, сохраните связь между исходным объектом и документом, чтобы
позднее отключить доступ.

Методы публичной ссылки не проверяют права пользователя. До вызова
`enablePublicUrl()` проверьте право читать исходный объект и разрешение на
публикацию документа. Используйте модель прав модуля, который управляет
исходным объектом и документом.

После завершения внешнего сценария отключите ссылку и убедитесь, что она больше
не связана с документом. Не считайте удаление локально сохраненного URL
отключением доступа: нужно изменить состояние самого документа.

## Параметры

- `enablePublicUrl(bool $status = true)` — включить или отключить ссылку.
- `getPublicUrl(bool $absolute = true)` — абсолютный URL или `null`, если ссылка не включена.
- `publicUrl` — ключ результата при включенной ссылке.
- `publicUrlView` — время просмотра публичной ссылки, если сохранено.

## Пример

```php
use Bitrix\DocumentGenerator\Document;

$document = Document::loadById($documentId);

if ($document === null)
{
    throw new \RuntimeException('Документ не найден');
}

$result = $document->enablePublicUrl();

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$publicUrl = $document->getPublicUrl();

if ($publicUrl === null)
{
    throw new \RuntimeException('Публичная ссылка не создана');
}
```

```php
$result = $document->enablePublicUrl(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

if ($document->getPublicUrl() !== null)
{
    throw new \RuntimeException('Публичная ссылка не отключена');
}
```

## Антипаттерны

### ❌ Публикация без проверки права на публикацию
**Почему плохо:** методы ссылки не проверяют права. Любой код с идентификатором документа может открыть данные внешнему получателю.
**Как надо:** до `enablePublicUrl()` проверить права модуля и доступ к исходному объекту.

### ❌ Запись публичной ссылки в журнал или текст ошибки
**Почему плохо:** ссылка дает доступ без авторизации. Журналы и ошибки видны шире, чем предполагалось.
**Как надо:** не логировать URL и не включать его в публичные сообщения.

### ❌ Сборка ссылки из идентификатора и хеша
**Почему плохо:** адрес и хеш формирует модуль. Ручная сборка обходит проверки и ломается при изменении маршрута.
**Как надо:** получать URL только через `getPublicUrl()`.

## Связанные разделы

- @docs/modules/documentgenerator/components/embedding.md — способы встраивания.
- @docs/modules/documentgenerator/permissions/documents.md — проверки перед публикацией.
- @docs/modules/documentgenerator/files/get-file.md — получение файла.
- @docs/modules/documentgenerator/components/authorized-component.md — авторизованный просмотр.
