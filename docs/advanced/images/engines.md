---
title: "Движки обработки изображений: GD2 и Imagick"
description: "Выбор движка Bitrix\\Main\\File\\Image: GD2 по умолчанию и Imagick с настройкой main.imageEngine в .settings.php и параметрами конструктора."
ai_summary: "Библиотека Bitrix\\Main\\File\\Image поддерживает движки GD2 и Imagick с одинаковым интерфейсом. GD2 работает без настройки, Imagick экономит память и поддерживает анимированные GIF. Движок задается сервисом main.imageEngine в .settings.php."
tags: [bitrix, images, gd, imagick, d7, configuration]
---

# Движки обработки изображений: GD2 и Imagick

## Описание

В Bitrix Framework доступна библиотека для обработки изображений. Она позволяет загружать изображения, изменять их и сохранять результат. Работа не зависит от выбранного движка обработки. Основной класс библиотеки — `Bitrix\Main\File\Image`.

Библиотека поддерживает два движка. Интерфейс класса `Bitrix\Main\File\Image` одинаковый для обоих вариантов.

- **GD2** — для базовых операций, работает без настройки. Используется по умолчанию, если движок не указан в `.settings.php`.
- **Imagick** — для обработки больших изображений, анимированных GIF и сложных фильтров.

Движок `Bitrix\Main\File\Image\Gd` использует встроенное в PHP-расширение GD2. Он работает без дополнительной настройки и подходит для большинства задач: изменить размер, повернуть изображение, наложить водяной знак, применить базовые фильтры. GD2 поддерживает формат WebP, если PHP собран с соответствующей библиотекой.

Движок `Bitrix\Main\File\Image\Imagick` использует расширение Imagick на основе библиотеки ImageMagick. Он потребляет меньше памяти, поддерживает анимированные GIF и сложные операции. Формат WebP поддерживается всегда.

## Границы

- Покрывает: движки `Bitrix\Main\File\Image\Gd` и `Imagick`, выбор через сервис `main.imageEngine`, параметры Imagick `allowAnimatedImages`, `maxSize`, `substImage`, `jpegLoadSize`.
- Не покрывает: загрузку и методы обработки, сохранение и освобождение памяти.
- Смежное — `@docs/advanced/images/load-and-process.md`, `@docs/advanced/images/save-and-cleanup.md`.

## Как выбрать

- Базовые операции без настройки — GD2, движок по умолчанию.
- Большие изображения, анимированные GIF или сложные фильтры — Imagick.
- Нужен WebP независимо от сборки PHP — Imagick.

## Параметры

Чтобы явно указать GD2, добавьте настройку в `/bitrix/.settings.php`:

```php
return [
    'services' => [
        'value' => [
            'main.imageEngine' => [
                'className' => '\Bitrix\Main\File\Image\Gd',
            ],
        ],
        'readonly' => true,
    ],
];
```

Параметры конструктора Imagick:

- `allowAnimatedImages` — обрабатывать все кадры анимированных GIF.
- `maxSize` — максимальные допустимые размеры изображения.
- `substImage` — путь к изображению-заглушке при превышении `maxSize`.
- `jpegLoadSize` — принудительное масштабирование JPEG при загрузке для экономии памяти.

## Пример

Настройка Imagick в `/bitrix/.settings.php`:

```php
return [
    'services' => [
        'value' => [
            'main.imageEngine' => [
                'className' => '\Bitrix\Main\File\Image\Imagick',
                'constructorParams' => [
                    null,
                    [
                        'allowAnimatedImages' => true,
                        'maxSize' => [10000, 10000],
                        'substImage' => '/home/bitrix/www/image.png',
                        'jpegLoadSize' => [2000, 2000],
                    ],
                ],
            ],
        ],
        'readonly' => true,
    ],
];
```

Расширение Imagick не входит в стандартную поставку PHP, но доступно в виртуальной машине VMBitrix. Чтобы включить расширение, выполните команды в меню виртуальной машины:

```swift
/root/menu.sh
Manage pool web servers
Manage PHP extensions
Enable imagick extension
```

Если настройки отсутствуют, система автоматически использует движок `Bitrix\Main\File\Image\Gd`.

## Чек-лист

- [ ] Движок задан сервисом `main.imageEngine`, а не выбран вручную в коде?
- [ ] Для Imagick заданы `maxSize` и `substImage`?
- [ ] `allowAnimatedImages` включен, если обрабатываются анимированные GIF?
- [ ] Расширение Imagick установлено и доступно в PHP?

## Связанные разделы

- @docs/advanced/images/load-and-process.md — загрузка и обработка изображения.
- @docs/advanced/images/save-and-cleanup.md — сохранение и освобождение памяти.
