---
title: "Форматы и конвертация файлов в ui.viewer"
description: "Типы просмотрщика image, video, audio, document, code, unknown в ui.viewer, ограничения размера, конвертация через transformer и generatePreview."
ai_summary: "PreviewManager выбирает тип по CONTENT_TYPE, затем по расширению. image открывает gif, jpeg, png, webp, bmp; code — текстовые файлы до 2 Мб; unknown показывает заглушку со скачиванием. Офисные документы конвертируются в PDF модулем transformer, видео — в MP4. generatePreview() ставит файл в очередь заранее."
tags: [bitrix, ui, viewer, php, formats, transformer]
---

# Форматы и конвертация файлов в ui.viewer

## Описание

Тип просмотрщика выбирает класс `PreviewManager` по `CONTENT_TYPE` файла. Если тип не совпал ни с одним встроенным классом, менеджер повторяет поиск по расширению имени файла.

## Границы

- Покрывает: типы `image`, `video`, `audio`, `document`, `code`, `unknown`, ограничения размера, конвертацию через `transformer` и `generatePreview()`.
- Не покрывает: разметку ссылки, точку отдачи файла и JavaScript API.
- Смежное — `@docs/ui/data/viewer.md`; отдача — `@docs/ui/data/viewer-endpoint.md`.

## Как выбрать

- Офисный документ должен открываться — нужен `transformer`; долгую конвертацию запускают заранее через `generatePreview()`.

## Параметры

| Тип | Что открывает |
| --- | --- |
| `image` | `image/gif`, `image/jpeg`, `image/png`, `image/webp`, `image/bmp`; запрашивается копия до `1920` пикселей по большей стороне |
| `video` | `video/mp4`, `video/webm`, `video/ogg`, `video/quicktime`, `video/x-flv` |
| `audio` | `audio/mp3`, `audio/mpeg`, `audio/ogg`, `audio/mp4`, `audio/x-m4a` |
| `document` | `application/pdf` |
| `code` | Текстовые файлы и код: `text/plain`, `text/html`, `text/css`, `text/markdown`, `text/csv`, `application/json`, `application/xml`, `application/x-php`, `text/javascript` и другие. Файл больше `2` Мб открывается как неизвестный |
| `unknown` | Остальные файлы: заглушка с кнопкой скачивания |

Офисные документы открываются через конвертацию в PDF модулем `transformer`: файл неизвестного типа уходит на преобразование, просмотрщик ждет результат и показывает копию. Предельный размер: документы — `10` Мб (для Битрикс24 — `40` Мб), видео — `300` Мб (для коммерческого Битрикс24 — `3072` Мб). Значения меняют настройки `max_size_for_document_transformation` и `max_size_for_video_transformation` модуля `main`.

После запуска конвертации просмотрщик ждет копию: с Push and Pull уведомление приходит само, без него сервер опрашивается каждые `5` секунд. Ожидание ограничено `22` секундами, затем выводится сообщение о неудаче со ссылкой на скачивание.

`generatePreview()` класса `PreviewManager` ставит файл в очередь заранее и возвращает `Result` с ошибками постановки; без `transformer` возвращает `null`.

## Пример

```php
<?php

use Bitrix\Main\UI\Viewer\PreviewManager;

$result = (new PreviewManager())->generatePreview($fileId);
if ($result !== null && !$result->isSuccess())
{
    // здесь записываем ошибки постановки в очередь в журнал
}
```

## Антипаттерны

### ❌ Расчет на просмотр офисного файла без transformer
```php
// ПЛОХО: файл останется типом unknown
$attributes = ItemAttributes::tryBuildByFileId($fileId, $url);
```
**Почему плохо:** без модуля `transformer` файл, для которого нет своего класса, остается типом `unknown` — пользователь увидит только заглушку со скачиванием.
**Как надо:** устанавливать `transformer` или добавлять свой тип файла.

### ❌ Большой текстовый файл в типе code
```php
// ПЛОХО: файл больше 2 Мб откроется как неизвестный
$attributes = ItemAttributes::tryBuildByFileId($logFileId, $url);
```
**Почему плохо:** для типа `code` действует ограничение `2` Мб; крупнее файл открывается как `unknown`.
**Как надо:** учитывать ограничение и предлагать скачивание для больших логов.

### ❌ Ожидание мгновенной конвертации
**Почему плохо:** просмотрщик ждет готовую копию и ограничен `22` секундами; при долгой конвертации пользователь увидит сообщение о неудаче.
**Как надо:** запускать `generatePreview()` заранее, например сразу после загрузки файла.

## Чек-лист

- [ ] Для офисных документов установлен модуль `transformer`?
- [ ] Текстовые файлы больше 2 Мб не рассчитывают на тип `code`?
- [ ] `generatePreview()` вызывается заранее для тяжелых файлов?
- [ ] Учтены настройки `max_size_for_document_transformation` и лимит видео?
- [ ] Сценарий предполагает предел ожидания конвертации в 22 секунды?

## Связанные разделы

- @docs/ui/data/viewer.md — разметка ссылки.
- @docs/ui/data/viewer-endpoint.md — отдача файла.
- @docs/ui/data/viewer-js.md — JavaScript API.
