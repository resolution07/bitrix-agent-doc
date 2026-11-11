---
title: "Каталог иконок типов файлов Disk и DiskCompact"
description: "Иконки типов файлов Диска: полный и компактный наборы Disk и DiskCompact, значения из объектов и CSS-классы ui.icon-set.disk."
ai_summary: "Disk и DiskCompact показывают типы файлов: документы, таблицы, архивы, изображения, папки. Оба набора подключаются расширением ui.icon-set.disk и имеют фиксированные цвета — параметр color для них не применяется."
tags: [bitrix, ui, icons, disk, files, reference]
---

# Каталог иконок типов файлов Disk и DiskCompact

## Описание

`Disk` и `DiskCompact` — цветные иконки типов файлов Диска: документы, таблицы, презентации, архивы, изображения, аудио, видео и папки. Оба набора подключаются одним CSS-расширением `ui.icon-set.disk`.

У иконок этих наборов фиксированные цвета, поэтому параметр `color` у `Icon` и `BIcon` для них не применяется. `DiskCompact` используют в плотных списках, где нужен уменьшенный вариант иконки.

## Параметры

Таблицы содержат значения из объектов `Disk` и `DiskCompact` и соответствующие CSS-классы.


### Disk

#|
|| **Значение** | **CSS-класс** ||
|| Disk.DOC | doc ||
|| Disk.DOCX | docx ||
|| Disk.PDF | pdf ||
|| Disk.XLS | xls ||
|| Disk.XLSX | xlsx ||
|| Disk.PPT | ppt ||
|| Disk.PPTX | pptx ||
|| Disk.ZIP | zip ||
|| Disk.RAR | rar ||
|| Disk.ARCHIVE | archive ||
|| Disk.PSD | psd ||
|| Disk.TXT | txt ||
|| Disk.PHP | php ||
|| Disk.BOARD | board ||
|| Disk.ODF | odf ||
|| Disk.ODT | odt ||
|| Disk.ODS | ods ||
|| Disk.ODP | odp ||
|| Disk.AUDIO | audio ||
|| Disk.IMAGE | image ||
|| Disk.VIDEO | video ||
|| Disk.COMPLEX_GRAPHIC | complex-graphic ||
|| Disk.SIGN | sign ||
|| Disk.SCRIPTS | scripts ||
|| Disk.TEXT | text ||
|| Disk.ADD | add ||
|| Disk.PHOTO | photo ||
|| Disk.EMPTY | empty ||
|| Disk.LOADING | loading ||
|| Disk.FOLDER | folder ||
|| Disk.FOLDER_GROUP | folder-group ||
|| Disk.FOLDER_SHARED | folder-shared ||
|| Disk.FOLDER_COLLAB | folder-collab ||
|| Disk.FOLDER_24 | folder-24 ||
|| Disk.FOLDER_PERSON | folder-person ||
|#

### DiskCompact

#|
|| **Значение** | **CSS-класс** ||
|| DiskCompact.DOC | doc-compact ||
|| DiskCompact.DOCX | docx-compact ||
|| DiskCompact.PDF | pdf-compact ||
|| DiskCompact.XLS | xls-compact ||
|| DiskCompact.XLSX | xlsx-compact ||
|| DiskCompact.PPT | ppt-compact ||
|| DiskCompact.PPTX | pptx-compact ||
|| DiskCompact.ZIP | zip-compact ||
|| DiskCompact.RAR | rar-compact ||
|| DiskCompact.ARCHIVE | archive-compact ||
|| DiskCompact.PSD | psd-compact ||
|| DiskCompact.TXT | txt-compact ||
|| DiskCompact.PHP | php-compact ||
|| DiskCompact.BOARD | board-compact ||
|| DiskCompact.ODF | odf-compact ||
|| DiskCompact.ODT | odt-compact ||
|| DiskCompact.ODS | ods-compact ||
|| DiskCompact.ODP | odp-compact ||
|| DiskCompact.AUDIO | audio-compact ||
|| DiskCompact.IMAGE | image-compact ||
|| DiskCompact.VIDEO | video-compact ||
|| DiskCompact.COMPLEX_GRAPHIC | complex-graphic-compact ||
|| DiskCompact.SIGN | sign-compact ||
|| DiskCompact.SCRIPTS | scripts-compact ||
|| DiskCompact.TEXT | text-compact ||
|| DiskCompact.ADD | add-compact ||
|| DiskCompact.PHOTO | photo-compact ||
|| DiskCompact.EMPTY | empty-compact ||
|| DiskCompact.LOADING | loading-compact ||
|| DiskCompact.FOLDER | folder-compact ||
|| DiskCompact.FOLDER_GROUP | folder-group-compact ||
|| DiskCompact.FOLDER_SHARED | folder-shared-compact ||
|| DiskCompact.FOLDER_COLLAB | folder-collab-compact ||
|| DiskCompact.FOLDER_24 | folder-24-compact ||
|| DiskCompact.FOLDER_PERSON | folder-person-compact ||
|#

## Пример

```js
import { Icon, Disk } from 'ui.icon-set.api.core';
import 'ui.icon-set.disk';

const icon = new Icon({
    icon: Disk.PDF,
    size: 24,
});

document.getElementById('icon-container').append(icon.render());
```

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки иконок.
- @docs/ui/icons/icon-sets.md — наборы и их CSS-расширения.
- @docs/ui/icons/js-icon.md — создание иконки классом `Icon`.
- @docs/ui/icons/html.md — вывод иконки через CSS-классы.
