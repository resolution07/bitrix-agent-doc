---
title: "Загрузка и обработка изображений"
description: "Безопасная загрузка изображения классом Image: метаданные getInfo, EXIF-ориентация, load и методы resize, filter, watermark."
ai_summary: "Изображение загружается в три шага: создать объект Image с путем, получить метаданные getInfo() и вызвать load(). Обработка выполняется методами rotate(), resize(), filter(), drawWatermark() и другими, которые возвращают bool."
tags: [bitrix, images, imageprocessing, exif, d7]
---

# Загрузка и обработка изображений

## Описание

Чтобы безопасно загрузить изображение и сэкономить ресурсы, выполните три шага.

1. **Создать объект изображения.** Создайте объект `\Bitrix\Main\File\Image` и передайте путь к файлу. Этот шаг не загружает изображение в память — он связывает объект с файлом на диске.
2. **Получить метаданные.** Получите информацию о файле, чтобы проверить параметры до выделения ресурсов.
3. **Загрузить изображение.** Вызовите метод `load()`, чтобы загрузить изображение в память.

Если файл поврежден или превышает лимит `maxSize`, `load()` вернет `false`.

## Границы

- Покрывает: `\Bitrix\Main\File\Image` — создание объекта, `getInfo()` и геттеры `Info`, `getExifData()`, `load()`, `rotate()`, `resize()`, `filter()`, `drawWatermark()`, классы `Rectangle`, `Mask`, `ImageWatermark`.
- Не покрывает: выбор движка GD2 или Imagick, сохранение результата и `clear()`.
- Смежное — `@docs/advanced/images/engines.md`, `@docs/advanced/images/save-and-cleanup.md`.

## Как выбрать

- Нужно вписать по меньшей стороне — `Image::RESIZE_PROPORTIONAL`.
- Нужно вписать по большей стороне — `Image::RESIZE_PROPORTIONAL_ALT`.
- Нужен точный размер с обрезкой — `Image::RESIZE_EXACT`.

## Параметры

Метод `getInfo()` возвращает объект `Bitrix\Main\File\Image\Info` с геттерами:

- `getWidth()` — ширина в пикселях.
- `getHeight()` — высота в пикселях.
- `getMime()` — MIME-тип.
- `getFormat()` — числовой код формата.

Для JPEG доступны EXIF-данные через `getExifData()`. Некоторые камеры не поворачивают изображение, а записывают ориентацию в EXIF. Исправить ориентацию можно методом `autoRotate($orientation)`, который ожидает значение от 1 до 8 по стандарту EXIF.

Методы обработки:

- `rotate($angle, $bgColor)` — повернуть по часовой стрелке.
- `flipVertical()`, `flipHorizontal()` — отразить.
- `autoRotate($orientation)`, `setOrientation($orientation)` — ориентация.
- `resize($source, $destination)` — изменить размер.
- `blur($sigma)` — размыть.
- `filter($mask)` — применить фильтр на основе свертки.
- `drawWatermark($watermark)` — наложить водяной знак.
- `getWidth()`, `getHeight()`, `getDimensions()` — актуальные размеры.

Все методы возвращают `bool`: `true` при успехе, `false` — при ошибке.

## Пример

Загрузка:

```php
use Bitrix\Main\File\Image;

$image = new Image("/home/bitrix/www/sticker.gif");

$info = $image->getInfo();
echo $info->getWidth(); // ширина

if ($image->load())
{
    // изображение успешно загружено и готово к обработке
}
```

EXIF-ориентация:

```php
$exif = $image->getExifData();
$orientation = $exif['Orientation'] ?? 1;
```

Изменение размера:

```php
use Bitrix\Main\File\Image;
use Bitrix\Main\File\Image\Rectangle;

$image = new Image('/home/bitrix/www/sticker.gif');

if ($image->load())
{
    // Исходный прямоугольник по текущим размерам изображения
    $source = new Rectangle($image->getWidth(), $image->getHeight());

    // Целевой прямоугольник с максимальными размерами
    $destination = new Rectangle(400, 400);

    // Корректируем $destination с учетом режима пропорций
    if ($source->resize($destination, Image::RESIZE_PROPORTIONAL))
    {
        $image->resize($source, $destination);
    }
}
```

Режимы изменения размера: `Image::RESIZE_PROPORTIONAL` — вписать по меньшей стороне, `Image::RESIZE_PROPORTIONAL_ALT` — по большей стороне, `Image::RESIZE_EXACT` — заполнить с возможной обрезкой.

Фильтр резкости и водяной знак:

```php
use Bitrix\Main\File\Image;
use Bitrix\Main\File\Image\Mask;

$image = new Image('/home/bitrix/www/sticker.gif');

if ($image->load())
{
    $image->filter(Mask::createSharpen(15));
}
```

```php
use Bitrix\Main\File\Image;
use Bitrix\Main\File\Image\ImageWatermark;

$image = new Image('/home/bitrix/www/sticker.gif');

if ($image->load())
{
    $watermark = new ImageWatermark("/home/bitrix/www/watermark.png");
    $watermark->setAlpha(70); // прозрачность 70%
    $image->drawWatermark($watermark);
}
```

Вспомогательные классы: `Color` (RGBA), `Rectangle` (область), `Mask` (матрица 3×3), `ImageWatermark` и `TextWatermark`. Для текстового водяного знака используется `Image\TextWatermark($text, $font, Color $color = null)`, текст автоматически конвертируется в UTF-8 из кодировки текущего сайта.

## Антипаттерны

### ❌ Загрузка без проверки размеров
```php
// ПЛОХО
$image = new Image($file);
$image->load(); // сразу, без getInfo()
```
**Почему плохо:** большой файл может исчерпать память PHP до того, как обнаружится превышение лимита.
**Как надо:** проверять размеры заранее через `getInfo()`/`exceedsMaxSize()` и только потом вызывать `load()`.

## Чек-лист

- [ ] Метаданные получены через `getInfo()` до вызова `load()`?
- [ ] Результат `load()` проверяется на `false`?
- [ ] Для JPEG учтена EXIF-ориентация через `autoRotate()`?
- [ ] Режим `resize()` соответствует задаче: вписать, заполнить или точный размер?
- [ ] Результаты методов обработки проверяются на `bool`?

## Связанные разделы

- @docs/advanced/images/engines.md — выбор движка обработки.
- @docs/advanced/images/save-and-cleanup.md — сохранение результата.
