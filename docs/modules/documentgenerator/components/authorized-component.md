---
title: "Собственный компонент для авторизованного просмотра"
description: "Компонент /local/components: входные параметры, два уровня доступа, получение ссылок и подготовка шаблона."
ai_summary: "Компонент получает DOCUMENT_ID, проверяет canViewDocuments и hasAccess, затем getFile(false) и передает в шаблон downloadUrl, pdfUrl, imageUrl, printUrl. Не кеширует права и URL, не собирает ссылки вручную, различает ошибки загрузки и доступа."
tags: [bitrix, documentgenerator, components, custom, view, permissions]
---

# Собственный компонент для авторизованного просмотра

## Описание

Для собственного раздела создайте компонент в пространстве имен приложения
внутри `/local/components/`. Компонент должен получать только необходимые
идентификаторы, проверять доступ на сервере и передавать в шаблон
подготовленные данные.

Передавайте идентификатор документа из серверных данных страницы после проверки
прав пользователя на исходный объект. Приведите значение к целому числу и
отклоните запрос, если идентификатор отсутствует. Не передавайте из HTTP-запроса
класс провайдера, имя модуля, путь к шаблону компонента или готовую ссылку на
файл без проверки.

До получения файла выполните две независимые проверки:
`Driver::getInstance()->getUserPermissions($userId)->canViewDocuments()` и
`Document::hasAccess($userId)`. Если документ связан с объектом другого модуля,
примените и модель прав этого модуля.

Загрузите документ методом `loadById()`. Для сохраненного документа вызовите
`getFile(false)`, чтобы получить текущие ссылки без постановки новой задачи
преобразования. Передавайте в шаблон только нужные интерфейсу значения:
`downloadUrl`, `pdfUrl`, `imageUrl`, `printUrl`, идентификатор и безопасное
название.

Компонент не должен использовать общий кеш: ссылки и результат проверки прав
зависят от пользователя и текущего состояния документа.

## Границы

- Покрывает: собственный компонент в `/local/components/`: `canViewDocuments()`, `hasAccess()`, `getFile(false)`, ключи `DOWNLOAD_URL`, `PDF_URL`, `IMAGE_URL`, `PRINT_URL`.
- Не покрывает: выбор способа встраивания и управление публичной ссылкой.
- Смежное — `@docs/modules/documentgenerator/components/embedding.md`; `@docs/modules/documentgenerator/files/get-file.md`.

## Параметры

- `DOCUMENT_ID` — входной идентификатор документа.
- `canViewDocuments()` — разрешение модуля.
- `Document::hasAccess($userId)` — доступ к данным провайдера.
- `getFile(false)` — ссылки без преобразования.
- `DOWNLOAD_URL`, `PDF_URL`, `IMAGE_URL`, `PRINT_URL` — ключи `$arResult`.

## Пример

```php
public function executeComponent(): void
{
    if (!Loader::includeModule('documentgenerator'))
    {
        ShowError('Модуль documentgenerator не установлен');

        return;
    }

    $documentId = (int)($this->arParams['DOCUMENT_ID'] ?? 0);
    $userId = (int)CurrentUser::get()->getId();

    if ($documentId <= 0)
    {
        ShowError('Не передан идентификатор документа');

        return;
    }

    $permissions = Driver::getInstance()->getUserPermissions($userId);

    if (!$permissions->canViewDocuments())
    {
        ShowError('Нет разрешения на просмотр документов');

        return;
    }

    $document = Document::loadById($documentId);

    if ($document === null || !$document->hasAccess($userId))
    {
        ShowError('Документ не найден или недоступен');

        return;
    }

    $result = $document->getFile(false);

    if (!$result->isSuccess())
    {
        ShowError(implode('; ', $result->getErrorMessages()));

        return;
    }

    $data = $result->getData();
    $this->arResult = [
        'ID' => (int)$document->ID,
        'TITLE' => $document->getTitle(),
        'DOWNLOAD_URL' => (string)($data['downloadUrl'] ?? ''),
        'PDF_URL' => (string)($data['pdfUrl'] ?? ''),
        'IMAGE_URL' => (string)($data['imageUrl'] ?? ''),
        'PRINT_URL' => (string)($data['printUrl'] ?? ''),
    ];

    $this->includeComponentTemplate();
}
```

## Антипаттерны

### ❌ Разные сообщения для отсутствующего документа и отказа
**Почему плохо:** текст ошибки раскрывает существование чужого документа.
**Как надо:** объединять случаи в одно сообщение «не найден или недоступен».

### ❌ Сборка URL из `FILE_ID` или идентификатора документа
**Почему плохо:** путь зависит от хранилища и обходит проверки доступа.
**Как надо:** использовать ссылки из успешного `Result`.

### ❌ Кеширование результата `hasAccess()` и URL
**Почему плохо:** права и файлы меняются между запросами. Кеш покажет данные пользователю без доступа.
**Как надо:** проверять права и получать ссылки для каждого запроса.

## Чек-лист

- [ ] Компонент получает только `DOCUMENT_ID`, приведенный к целому числу?
- [ ] `canViewDocuments()` и `hasAccess($userId)` проверены до `getFile()`?
- [ ] Ссылки берутся из `Result`, а не собираются из `FILE_ID`?
- [ ] Результат `hasAccess()` и URL не кешируются?
- [ ] Отсутствие документа и отказ дают одинаковое сообщение?

## Связанные разделы

- @docs/modules/documentgenerator/components/embedding.md — выбор способа.
- @docs/modules/documentgenerator/permissions/documents.md — проверки доступа.
- @docs/modules/documentgenerator/files/get-file.md — получение файла.
- @docs/framework/components/component-basics.md — общие правила компонентов.
