---
title: "Ответы контроллера: JSON, файлы, изображения"
description: "Типы ответов контроллера Bitrix: Json и AjaxJson, Response\\File и BFile, ResizedImage, правила безопасной отдачи файлов и ограничения на размеры."
ai_summary: "По умолчанию контроллер возвращает JSON с полями status, data, errors. Response\\File отдает файл с диска, BFile — из таблицы файлов, ResizedImage — изображение заданного размера. Размеры нельзя брать из запроса напрямую."
tags: [bitrix, controllers, responses, json, files, images]
---

# Ответы контроллера: JSON, файлы, изображения

## Описание

Контроллер поддерживает разные типы ответов: `AjaxJson`, `HttpResponse`, `Response\File`, `Response\BFile`, `Response\ResizedImage`, `Response\Component`, `Response\HtmlContent`, `Response\Json`, `Response\OpenDesktopApp`, `Response\OpenMobileApp`, `Response\Redirect`, `Response\Zip\Archive`.

JSON используется по умолчанию. Явно создавайте `Json`, если нужен ответ без полей `status` и `errors`.

Чтобы вернуть файлы, используйте классы `Response\File` и `Response\BFile`. `Response\File` возвращает файл с диска, а `Response\BFile` — файл из таблицы файлов. Для файла с диска объект `Bitrix\Main\IO\File` проверяет существование и формирует ответ с именем и MIME-типом.

`Response\ResizedImage` возвращает изображение заданного размера. Не передавайте размеры изображения напрямую из запроса: используйте фиксированные значения или подписанные параметры. Иначе любой посетитель сможет запросить ресайз в произвольном размере и создать нагрузку.

Если файл или изображение не найдены, добавьте ошибку через `$this->addError()` и верните `null` — контроллер сформирует стандартный ответ со статусом `error`.

## Границы

- Покрывает: типы ответов контроллера — `AjaxJson`, `Json`, `Response\File`, `BFile`, `ResizedImage`, правила безопасной отдачи файлов.
- Не покрывает: HTML-ответы и рендеринг, общую настройку заголовков `HttpResponse`.
- Смежное — `@docs/framework/controllers/rendering.md`, `@docs/framework/request-response/response-formats.md`.

## Как выбрать

- Нужен чистый JSON без `status` и `errors` — `Response\Json`.
- Файл лежит на диске — `Response\File`; запись в `b_file` — `Response\BFile`.
- Нужна картинка заданного размера — `Response\ResizedImage` с фиксированными размерами.

## Параметры

- `new FileResponse($path, $name, $contentType)` — ответ с файлом с диска.
- `BFile::createByFileId((int)$fileId)` — ответ с файлом из `b_file`.
- `ResizedImage::createByImageId((int)$imageId, $width, $height)` — ответ с ресайзом.
- `addError(new Error($message, $code))` — ошибка в стандартном ответе.

## Пример

```php
public function exportAction(string $type): ?FileResponse
{
    $filePath = Application::getDocumentRoot() . '/upload/export/iblock-' . $type . '.csv';
    $file = new File($filePath);
    if (!$file->isExists())
    {
        $this->addError(new Error('Export file not found', 'EXPORT_FILE_NOT_FOUND'));

        return null;
    }

    return new FileResponse($file->getPath(), $file->getName(), 'text/csv');
}
```

```php
#[\Bitrix\Main\Engine\ActionFilter\Attribute\Rule\Authentication]
public function resizePhotoAction(CurrentUser $user): ?ResizedImage
{
    $user = UserTable::getList([
        'select' => ['PERSONAL_PHOTO'],
        'filter' => ['ID' => $user->getId()],
    ])->fetch();

    if (!$user || empty($user['PERSONAL_PHOTO']))
    {
        $this->addError(new Error('User photo not found', 'USER_PHOTO_NOT_FOUND'));

        return null;
    }

    return ResizedImage::createByImageId((int)$user['PERSONAL_PHOTO'], 100, 100);
}
```

## Антипаттерны

### ❌ Размеры изображения из параметров запроса
```php
// ПЛОХО
return ResizedImage::createByImageId($imageId, (int)$request->get('w'), (int)$request->get('h'));
```
**Почему плохо:** посетитель может запросить любой размер, что ведет к лишней нагрузке и заполнению диска кешем.
**Как надо:** использовать фиксированные размеры или подписанные параметры.

### ❌ Путь к файлу, собранный из ввода пользователя
**Почему плохо:** возможен выход за пределы каталога и отдача произвольных файлов сервера.
**Как надо:** передавать только идентификатор или проверенный тип и строить путь по белому списку.

## Чек-лист

- [ ] Размеры изображения берутся из фиксированных значений или подписанных параметров?
- [ ] Путь к файлу строится по белому списку, а не из ввода пользователя?
- [ ] При отсутствии файла добавлена ошибка через `addError()` и возвращен `null`?
- [ ] Для файлов из таблицы `b_file` используется `BFile`, а не `File`?
- [ ] Ответ без полей `status` и `errors` создан явно через `Json`?

## Связанные разделы

- @docs/framework/controllers/rendering.md — HTML-ответы и компоненты.
- @docs/framework/controllers/errors.md — обработка ошибок в контроллере.
- @docs/framework/request-response/response-formats.md — стандартные форматы ответов.
