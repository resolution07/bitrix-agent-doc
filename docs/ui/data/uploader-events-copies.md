---
title: "События загрузки и копии файлов Uploader"
description: "События Uploader: onUploadIsStarted, onFileIsUploaded, onPackageIsFinished, прерывание загрузки, ограничения и копии изображений."
ai_summary: "События загрузки делятся на пакетные и файловые: onUploadIsStarted, onUploadIsContinued, onPackageIsStarted, onPackageIsContinued, onFileIsStarted, onFileIsContinued, onFileIsUploaded, onPackageIsFinished. Обработчик прерывает загрузку, вернув false и записав причину в $error. Копии изображений задают в copies, недостающие создает checkCanvases()."
tags: [bitrix, uploader, php, events, images]
---

# События загрузки и копии файлов Uploader

## Описание

Вмешаться в загрузку можно только обработчиком. Подсистема вызывает обработчики в двух масштабах: события пакета относятся ко всему набору файлов в запросе, события файла — к каждому файлу отдельно. Загрузка идет несколькими запросами, поэтому у событий начала есть парные события продолжения.

## Границы

- Покрывает: события `onUploadIsStarted`, `onUploadIsContinued`, `onPackageIsStarted`, `onPackageIsContinued`, `onFileIsStarted`, `onFileIsContinued`, `onFileIsUploaded`, `onPackageIsFinished`, копии и `checkCanvases()`.
- Не покрывает: коды ошибок, создание своего обработчика и хранилище.
- Смежное — `@docs/ui/data/uploader.md`; обработчик — `@docs/ui/data/uploader-handler.md`.

## Как выбрать

- Отмена нужна для одного файла — `false` в событии файла; для всего пакета — `false` в событии пакета.

## Параметры

| Событие | Когда срабатывает | Аргументы |
| --- | --- | --- |
| `onUploadIsStarted` | При первом запросе загрузки для поля | `&$log`, `&$cidLog`, `&$post`, `&$files`, `&$error` |
| `onUploadIsContinued` | При следующих запросах той же загрузки | те же |
| `onPackageIsStarted` | При начале обработки нового пакета | те же |
| `onPackageIsContinued` | При продолжении обработки пакета | те же |
| `onFileIsStarted` | При появлении нового файла в пакете | `$hash`, `&$data`, `&$error` |
| `onFileIsContinued` | При появлении файла, часть которого уже загружена | `$hash`, `&$data`, `&$error` |
| `onFileIsUploaded` | При полной загрузке файла во временный каталог | `$hash`, `&$fileArray`, `&$log`, `&$cidLog`, `&$error` |
| `onPackageIsFinished` | При загрузке всех файлов пакета | `&$log`, `&$cidLog`, `&$post`, `&$response`, `&$error` |

Обработчик прерывает загрузку, если вернет `false`, записав причину в `$error` по ссылке. На событии пакета подсистема выбрасывает `NotImplementedException` с этим текстом, на событии файла записывает файлу ошибку `BXU350.1` и продолжает остальные файлы.

Ограничения: `uploadMaxFilesize`, `allowUpload`, `allowUploadExt` проверяются на сервере до попадания файла в обработчик. Размер сверяется первым: файл сверх предела получает `BXU347.3`. Тип проверяет `CFile::CheckFile()`. Параметры `uploadFileWidth` и `uploadFileHeight` ограничивают размеры только в браузере — на сервере таких проверок нет.

Копии: браузер уменьшает изображение на `canvas` и отправляет результат отдельным файлом; сервер по параметру `copies` разрешает имена копий. Размеры задают `width` и `height` с сохранением пропорций; копия `default` есть всегда. `checkCanvases()` создает недостающие копии на сервере из `default` и может наложить водяной знак.

## Пример

```php
$params['copies'] = [
    'preview' => [
        'width' => 320,
        'height' => 320,
    ],
    'thumbnail' => [
        'width' => 90,
        'height' => 90,
    ],
];
```

```php
$fileArray = $uploader->checkCanvases(
    $hash,
    $fileArray,
    [
        'medium' => [
            'width' => 600,
            'height' => 600,
        ],
    ]
);
```

## Антипаттерны

### ❌ Расчет на серверную проверку размеров изображения
```php
// ПЛОХО: uploadFileWidth/Height проверяются только в браузере
$params['uploadFileWidth'] = 800;
```
**Почему плохо:** на сервере таких проверок нет, и запрос в обход интерфейса их не заметит.
**Как надо:** проверять предельные размеры своим кодом в `onFileIsUploaded`.

### ❌ Обработчик возвращает false без текста ошибки
```php
// ПЛОХО: пользователь не узнает причину
public function handleFile($hash, &$fileArray, &$log, &$cidLog, &$error)
{
    return false;
}
```
**Почему плохо:** текст причины берется из аргумента `$error`; без него ошибка `BXU350.1` останется без объяснения.
**Как надо:** записывать причину в `$error` перед возвратом `false`.

### ❌ Попытка отменить загрузку вне обработчика
**Почему плохо:** подсистема не дает другого способа вмешаться в загрузку, кроме обработчиков событий.
**Как надо:** проверять условия в `onFileIsStarted` или `onFileIsUploaded` и возвращать `false` с текстом ошибки.

## Чек-лист

- [ ] Обработчик, возвращающий `false`, записывает причину в `$error`?
- [ ] Предельные размеры изображения проверяются на сервере, а не `uploadFileWidth`?
- [ ] Копии `preview` и `thumbnail` заданы в `copies` с размерами?
- [ ] `checkCanvases()` вызывается для недостающих копий?
- [ ] Отмена загрузки выполняется только через обработчик события?

## Связанные разделы

- @docs/ui/data/uploader.md — компонент и подключение.
- @docs/ui/data/uploader-handler.md — свой обработчик.
- @docs/ui/data/uploader-errors.md — коды ошибок.
