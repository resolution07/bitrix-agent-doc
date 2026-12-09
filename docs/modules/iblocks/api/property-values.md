---
title: "Значения свойств: файлы, HTML и справочники"
description: "Запись файловых свойств через PropertyValue и CFile, ресайз изображений, HTML-свойства и значения из highload-блока по UF_XML_ID."
ai_summary: "Файловые свойства требуют объект PropertyValue с ID файла и описанием; файл сохраняют через CFile::SaveFile и ресайзят CFile::ResizeImage. HTML передают строкой с фильтрацией HtmlFilter, справочник — значением UF_XML_ID записи highload-блока."
tags: [bitrix, iblock, properties, files, highload]
---

# Значения свойств: файлы, HTML и справочники

## Описание

ORM не работает с файлами так, как со строками или числами. Если для свойства
нужно заполнить описание, нельзя передавать `set('PHOTO', 123)`, где `123` —
идентификатор файла: ORM ожидает объект, который хранит `ID` файла и описание.
Для этого используют класс `Bitrix\Iblock\ORM\PropertyValue`.

Порядок для файлового свойства:

1. Сохранить файл через классическое API:
   `$fileId = \CFile::SaveFile(\CFile::MakeFileArray($path), 'iblock');`
2. Передать `ID` файла и описание в `new PropertyValue($fileId, 'Главное фото')`.
3. Установить значение свойства через `set()` или `addTo()`.

ORM не выполняет ресайз изображений: миниатюру создают вызовом
`CFile::ResizeImage()` сразу после `SaveFile()`. Для множественных файлов
`addTo()` вызывают каждый раз с новым `PropertyValue`.

HTML-свойство принимает строку с тегами напрямую. Если текст приходит
от пользователя, его обрабатывают через
`\Bitrix\Main\Text\HtmlFilter::getHtmlEncoder()->encode($userInput)`.

Свойство типа «Справочник» хранит `UF_XML_ID` записи highload-блока, а не `ID`.
Поэтому в элемент передают значение `UF_XML_ID`, например `cybersec`.

## Границы

- Покрывает: файловые свойства через `PropertyValue` и `CFile`, ресайз, HTML-свойства с `HtmlFilter`, значения справочника по `UF_XML_ID`.
- Не покрывает: создание самого свойства и чтение highload-блоков.
- Чтение highload — `@docs/modules/iblocks/api/highload.md`; создание элементов — `@docs/modules/iblocks/api/elements-create.md`; типы — `@docs/modules/iblocks/architecture/property-types.md`.

## Как выбрать

- Файловое свойство — `PropertyValue`; строковое или числовое — значение напрямую.
- Справочник — значение `UF_XML_ID`; числовой `ID` записи не подходит.
- HTML от пользователя — фильтр `HtmlFilter::getHtmlEncoder()->encode()`.

## Параметры

- `PropertyValue($fileId, $description)` — значение файлового свойства.
- `CFile::SaveFile()`, `CFile::MakeFileArray()`, `CFile::GetPath()` — файлы.
- `CFile::ResizeImage()` — создание миниатюры.
- `HtmlFilter::getHtmlEncoder()->encode()` — фильтрация HTML.
- `UF_XML_ID` — ключ записи highload-блока.

## Пример

```php
use Bitrix\Iblock\ORM\PropertyValue;

$photoId = \CFile::SaveFile(\CFile::MakeFileArray($_SERVER["DOCUMENT_ROOT"].'/images/main_photo.png'), 'iblock');
$otherId  = \CFile::SaveFile(\CFile::MakeFileArray($_SERVER["DOCUMENT_ROOT"].'/images/other_photo.png'), 'iblock');

$element = $elementNewsClass::createObject()
    ->setName('Новость с изображениями')
    ->setCode('news-image')
    ->set('PHOTO', new PropertyValue($photoId, 'Главное фото'))
    ->addTo('GALLERY', new PropertyValue($otherId, 'Дополнительный снимок'))
;

$element->save();
```

## Антипаттерны

### ❌ `set('PHOTO', $fileId)` без `PropertyValue`
**Почему плохо:** ORM ожидает объект значения, поэтому описание теряется,
а сохранение может завершиться ошибкой.
**Как надо:** `set('PHOTO', new PropertyValue($fileId, 'Описание'))`.

### ❌ Вывод пользовательского HTML без фильтрации
**Почему плохо:** прямой вывод значения свойства создает XSS-уязвимость.
**Как надо:** фильтровать входные данные через `HtmlFilter` и экранировать
вывод в шаблоне.

### ❌ Числовой `ID` записи highload-блока в свойстве-справочнике
**Почему плохо:** свойство хранит `UF_XML_ID`, поэтому числовой `ID` не найдет
запись и связь потеряется.
**Как надо:** передавать `UF_XML_ID` записи.

## Чек-лист

- [ ] Передается ли `PropertyValue` для файлового свойства вместе с описанием?
- [ ] Сохраняется ли файл через `CFile::SaveFile()` до установки значения?
- [ ] Создается ли миниатюра через `CFile::ResizeImage()`, а не ожиданием от ORM?
- [ ] Фильтруется ли пользовательский HTML через `HtmlFilter`?
- [ ] Передается ли в справочник `UF_XML_ID`, а не числовой `ID`?

## Связанные разделы

- @docs/modules/iblocks/api/highload.md — чтение highload-блоков.
- @docs/modules/iblocks/api/elements-create.md — создание элементов.
- @docs/modules/iblocks/architecture/property-types.md — типы свойств.
