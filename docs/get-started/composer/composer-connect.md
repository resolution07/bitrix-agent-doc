---
title: "Подключение Composer к Bitrix Framework"
description: "Три шага настройки Composer: разместить composer.json вне DOCUMENT_ROOT, указать путь в .settings.php и подключить стандартные зависимости ядра через Composer Merge Plugin."
ai_summary: "Чтобы Bitrix Framework автоматически подключал автозагрузчик, укажите composer.config_path в .settings.php. composer.json размещают вне DOCUMENT_ROOT, стандартные зависимости ядра подключают из bitrix/composer-bx.json через wikimedia/composer-merge-plugin, затем выполняют composer install."
tags: [bitrix, composer, settings, autoload, merge-plugin]
---

# Подключение Composer к Bitrix Framework

## Описание

Чтобы Bitrix Framework автоматически подключал автозагрузчик Composer, укажите путь к `composer.json` в файле `.settings.php`. Настройка состоит из трех шагов: разместить файл, указать путь к нему, подключить стандартные зависимости.

### Шаг 1. Разместить composer.json

Создайте `composer.json` за пределами `DOCUMENT_ROOT`, например в `/home/bitrix/`. Так конфигурация не будет доступна из браузера.

Если вынести файл за `DOCUMENT_ROOT` нельзя, разместите его в `/local/php_interface/` и закройте файл `composer.json` и папку `vendor` от веб-доступа.

В дистрибутиве есть пример файла конфигурации `/bitrix/composer.json.example`. Используйте его как основу для своего `composer.json`.

### Шаг 2. Указать путь к composer.json

Добавьте в файл `/home/bitrix/www/bitrix/.settings.php` настройку `composer.config_path`:

```php
return [
    'composer' => [
        'value' => [
            'config_path' => '/home/bitrix/composer.json'
        ]
    ]
];
```

Bitrix Framework не читает содержимое `composer.json`. По расположению файла он находит `vendor/autoload.php` и подключает его автоматически. Автозагрузчик появится после первой установки зависимостей на следующем шаге.

### Шаг 3. Подключить стандартные зависимости

Стандартные зависимости ядра описаны в файле `bitrix/composer-bx.json`. Подключите его к своему `composer.json` через плагин [Composer Merge Plugin](https://github.com/wikimedia/composer-merge-plugin). Для этого в ваш `composer.json` добавьте подключение плагина:

```json
{
   "require": {
       "wikimedia/composer-merge-plugin": "^2.0"
   },
   "extra": {
       "merge-plugin": {
           "include": [
               "/path/to/bitrix/composer-bx.json"
           ]
       }
   }
}
```

Путь `/path/to/bitrix/` — полный путь к папке `bitrix` на вашем сервере, например, `/home/bitrix/www/bitrix/`.

Установите зависимости из папки с `composer.json`:

```bash prompt="$"
$ cd /home/bitrix
$ composer install
```

Composer создаст папку `vendor/` рядом с `composer.json` и установит туда зависимости. Автозагрузчик `vendor/autoload.php` подключится автоматически — в коде подключать его вручную не нужно.

## Границы

- Покрывает: `composer.config_path` в `.settings.php`, размещение `composer.json`, подключение `composer-bx.json` через Composer Merge Plugin.
- Не покрывает: установку Composer и работу с отдельными пакетами.
- Смежное — `@docs/get-started/composer/composer-overview.md`; `@docs/get-started/composer/composer-packages.md`.

## Как выбрать

- Можно вынести файл за `DOCUMENT_ROOT` — разместить там; нельзя — `/local/php_interface/` с закрытием от веба.
- Нужны стандартные зависимости ядра — подключить `composer-bx.json` через merge-plugin; только свои пакеты — плагин не нужен.

## Параметры

- `composer.config_path` — абсолютный путь к `composer.json`; ключ настройки в `.settings.php`.
- `merge-plugin.include` — список подключаемых файлов зависимостей, например `/path/to/bitrix/composer-bx.json`.
- `composer install` — устанавливает зависимости и создает `vendor/` рядом с `composer.json`.

## Пример

```php
return [
    'composer' => [
        'value' => [
            'config_path' => '/home/bitrix/composer.json'
        ]
    ]
];
```

## Антипаттерны

### ❌ `composer.json` и `vendor/` внутри `DOCUMENT_ROOT` без защиты

**Почему плохо:** конфигурация зависимостей и исходный код пакетов становятся доступны из браузера.

**Как надо:** вынести `composer.json` за пределы `DOCUMENT_ROOT`. Если это невозможно — разместить в `/local/php_interface/` и закрыть `composer.json` и `vendor` от веб-доступа.

### ❌ Указывать неполный путь `/path/to/bitrix/` буквально

**Почему плохо:** путь из примера — шаблон. С таким значением Composer не найдет `composer-bx.json`, и стандартные зависимости ядра не установятся.

**Как надо:** подставить реальный полный путь к папке `bitrix`, например `/home/bitrix/www/bitrix/`.

## Чек-лист

- [ ] `composer.json` лежит вне `DOCUMENT_ROOT` или закрыт от веба?
- [ ] В `.settings.php` задан `composer.config_path`?
- [ ] В `merge-plugin.include` указан реальный полный путь к `composer-bx.json`?
- [ ] Автозагрузчик не подключается вручную через `require`?

## Связанные разделы

- @docs/get-started/composer/composer-overview.md — назначение Composer и проверка установки.
- @docs/get-started/composer/composer-packages.md — установка сторонних пакетов.
