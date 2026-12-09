---
title: "Свой обработчик загрузки Uploader"
description: "Класс Bitrix\\Main\\UI\\Uploader\\Uploader: параметры, checkPost, точка приема, подпись FileInputReceiver и сохранение файла в хранилище."
ai_summary: "\\Bitrix\\Main\\UI\\Uploader\\Uploader создают с параметрами и обработчиками, затем вызывают checkPost(). CFileUploader устарел. Служебная страница /bitrix/tools/upload.php требует авторизации и подписи FileInputReceiver::sign(). Файл сохраняют в onFileIsUploaded через CFile::SaveFile() и удаляют временный через deleteFile()."
tags: [bitrix, uploader, php, files, security]
---

# Свой обработчик загрузки Uploader

## Описание

Класс `\Bitrix\Main\UI\Uploader\Uploader` нужен, когда готовое поле не подходит: файл сохраняют не через `CFile::SaveFile()`, а своим кодом, либо к загрузке привязана дополнительная логика. Объект создают с параметрами и обработчиками, а затем вызывают метод `checkPost()` — он разбирает запрос браузера и выполняет ту операцию, которую браузер запросил.

Класс `CFileUploader` устарел: он продолжает работать как наследник `Uploader` и вызывает `checkPost()` прямо из конструктора. В новом коде используют `Uploader`.

## Границы

- Покрывает: `\Bitrix\Main\UI\Uploader\Uploader`, параметры `controlId`, `allowUpload`, `uploadMaxFilesize`, `copies`, `storage`, `events`, метод `checkPost()`, страницу `/bitrix/tools/upload.php`.
- Не покрывает: готовый компонент поля, хранилище и фрагменты.
- Смежное — `@docs/ui/data/uploader.md`; события — `@docs/ui/data/uploader-events-copies.md`.

## Как выбрать

- Готовое поле закрывает сценарий — брать компонент; нужна своя логика сохранения — `Uploader` с явным `checkPost()`.

## Параметры

| Параметр | Описание |
| --- | --- |
| `controlId` | Идентификатор поля загрузки, участвует в имени временного каталога. По умолчанию `fileUploader` |
| `allowUpload` | `A` — любые, `I` — изображения, `F` — только из `allowUploadExt`. По умолчанию `A` |
| `allowUploadExt` | Расширения через запятую для режима `F` |
| `uploadMaxFilesize` | Предельный размер файла в байтах, `0` — без ограничения |
| `copies` | Копии изображения: ключ — имя, значение — массив с `width` и `height` |
| `storage` | Хранилище временных файлов: `moduleId` (по умолчанию `main`) и `cloud` (по умолчанию `false`) |
| `events` | Обработчики событий загрузки |

Методы: `checkPost($checkPost = true)` разбирает запрос и выполняет операцию (`false` — разбирает GET и отдает файл на просмотр); `setHandler($name, $callback)`; `setControlId()`; `getParam($key)`; `deleteFile($hash)`; `checkCanvases($hash, &$file, $canvases, $watermark)`; статический `getPaths($tmpName)`.

Точка приема — страница, которая создает объект и вызывает `checkPost()`. Служебная страница `/bitrix/tools/upload.php` работает без своего кода, но требует авторизации и подписи параметров методом `\Bitrix\Main\UI\FileInputReceiver::sign()`; без подписи запрос отклоняется. Параметр `id` задает, что вернется в форму: `path` — путь к временному файлу, `hash` — идентификатор загрузки. Все режимы, кроме просмотра, проверяют идентификатор сессии и при провале выбрасывают `AccessDeniedException` с текстом `Bad sessid.`

## Пример

```php
<?php

use Bitrix\Main\UI\Uploader\Uploader;

class DocumentUploadHandler
{
    private ?Uploader $uploader = null;

    public function setUploader(Uploader $uploader): void
    {
        $this->uploader = $uploader;
    }

    public function handleFile($hash, &$fileArray, &$log, &$cidLog, &$error)
    {
        $fileId = \CFile::SaveFile($fileArray['files']['default'], 'catalog');
        if ($fileId <= 0)
        {
            $error = 'Файл не сохранен';

            return false;
        }

        $this->uploader->deleteFile($hash);

        $fileArray['file_id'] = $fileId;

        return true;
    }
}

$handler = new DocumentUploadHandler();

$uploader = new Uploader([
    'controlId' => 'documentScan',
    'allowUpload' => 'I',
    'storage' => [
        'moduleId' => 'catalog',
    ],
    'events' => [
        'onFileIsUploaded' => [$handler, 'handleFile'],
    ],
]);

$handler->setUploader($uploader);

$uploader->checkPost();
```

## Антипаттерны

### ❌ Использование устаревшего CFileUploader
```php
// ПЛОХО: checkPost() вызывается из конструктора
$uploader = new CFileUploader($params);
```
**Почему плохо:** класс устарел; в новом коде он закрепляет старый API и не позволяет управлять вызовом `checkPost()`.
**Как надо:** использовать `\Bitrix\Main\UI\Uploader\Uploader` и вызывать `checkPost()` явно.

### ❌ Сохранение без deleteFile()
```php
// ПЛОХО: файл останется во временном каталоге
$fileId = \CFile::SaveFile($fileArray['files']['default'], 'catalog');
```
**Почему плохо:** временный файл и его копии останутся до очистки по расписанию и будут занимать место дважды.
**Как надо:** вызывать `$this->uploader->deleteFile($hash)` после успешного сохранения.

### ❌ Своя точка приема без подписи
```php
// ПЛОХО: /bitrix/tools/upload.php отклонит запрос
$params = ['allowUpload' => 'I'];
```
**Почему плохо:** служебная страница собирает объект из подписанных параметров и без подписи запрос отклоняет.
**Как надо:** подписывать параметры через `FileInputReceiver::sign()` и передавать подпись в запросе.

## Исключения и legacy

- `CFileUploader` устарел: вызывает `checkPost()` из конструктора. В новом коде используют `\Bitrix\Main\UI\Uploader\Uploader`.

## Чек-лист

- [ ] `checkPost()` вызывается явно, а не из конструктора устаревшего класса?
- [ ] После сохранения вызывается `deleteFile($hash)`?
- [ ] Параметры служебной страницы подписаны через `FileInputReceiver::sign()`?
- [ ] Обработка ошибки сохранения возвращает `false` и текст в `$error`?
- [ ] Все режимы, кроме просмотра, проходят проверку идентификатора сессии?

## Связанные разделы

- @docs/ui/data/uploader.md — компонент и подключение.
- @docs/ui/data/uploader-events-copies.md — события и копии.
- @docs/ui/data/uploader-errors.md — разбор ошибок.
