---
title: "Быстрая установка продукта"
description: "Быстрая установка Bitrix через заранее подготовленный /bitrix/.settings.php: кодировка, кеш, cookies, обработка ошибок, подключение к базе и readonly."
ai_summary: "Быстрая установка пропускает первые шаги мастера. В папке /bitrix/ дистрибутива создают .settings.php с секциями utf_mode, cache_flags, cookies, exception_handling и connections. Параметр readonly определяет, можно ли менять настройки через API."
tags: [bitrix, get-started, installation, settings-php, quick-install, database]
---

# Быстрая установка продукта

## Описание

Быстрая установка пропускает первые шаги мастера и начинает установку продукта. Чтобы запустить быструю установку, создайте файл `.settings.php` с настройками в папке `/bitrix/` дистрибутива.

Параметр `readonly` определяет, можно ли менять настройки через API. Если `true` — настройки изменить нельзя.

## Границы

- Покрывает: быструю установку через заранее подготовленный `/bitrix/.settings.php` — `utf_mode`, `cache_flags`, `cookies`, `exception_handling`, `connections` и `readonly`.
- Не покрывает: обычный мастер установки и загрузку дистрибутива.
- Мастер установки — `@docs/get-started/installation/wizard.md`; загрузка дистрибутива — `@docs/get-started/installation/distribution-setup.md`.

## Как выбрать

- Нужно пропустить первые шаги мастера — создать `.settings.php` до запуска установки.
- Параметр должен меняться через API — задать `readonly => false`; иначе файл правят только вручную.

## Параметры

- `utf_mode` — кодировка сайта; `true` для UTF-8.
- `cache_flags` — время кеширования настроек сайта и домена в секундах.
- `cookies` — `secure` (только HTTPS) и `http_only` (доступ только через HTTP).
- `exception_handling` — режим отладки, типы обрабатываемых ошибок, логирование.
- `connections` — драйвер БД, хост, имя базы, логин, пароль и дополнительные опции.

## Пример

```php
<?php
return array (
    // настройки кодировки сайта
    'utf_mode' => array (
        'value' => true, // кодировка сайта, true для UTF-8
        'readonly' => true,
    ),
    // настройки кеширования
    'cache_flags' => array (
        'value' => array (
            'config_options' => 3600, // время кэширования настроек сайта в секундах
            'site_domain' => 3600, // время кэширования настроек домена
        ),
        'readonly' => false,
    ),
    // Параметры cookies
    'cookies' => array (
        'value' => array (
            'secure' => false, // использовать защищенное соединение HTTPS
            'http_only' => true, // разрешать доступ только через HTTP
        ),
        'readonly' => false,
    ),
    // настройки обработки ошибок
    'exception_handling' => array (
        'value' => array (
            'debug' => false, // режим отладки
            'handled_errors_types' => 4437, // типы обрабатываемых ошибок
            'exception_errors_types' => 4437, // типы исключений
            'ignore_silence' => false, // игнорировать @-оператор
            'assertion_throws_exception' => true, // преобразовывать assert в исключения
            'assertion_error_type' => 256, // тип ошибки для assert
            'log' => array ( // настройки логирования
                'settings' => array (
                    'file' => '/var/log/php/exceptions.log', // путь к лог-файлу
                    'log_size' => 1000000, // максимальный размер лога
                ),
            ),
        ),
        'readonly' => false,
    ),
    // Настройки подключения к базе данных
    'connections' => array (
        'value' => array (
            'default' => array (
                'className' => '\\Bitrix\\Main\\DB\\MysqliConnection', // драйвер БД
                'host' => 'localhost', // адрес сервера БД
                'database' => 'sitemanager0', // имя БД
                'login' => 'root', // пользователь БД
                'password' => '', // пароль пользователя
                'options' => 2, // дополнительные опции
            ),
        ),
        'readonly' => true,
    )
);
```

После установки файл остается в `/bitrix/.settings.php` и используется ядром при каждом запросе. Если `readonly` равно `false`, параметры можно менять через API; при `true` файл редактируют только вручную.

## Антипаттерны

### ❌ `debug => true` на рабочем сайте
**Почему плохо:** посетители видят стек вызовов и пути файлов, что раскрывает внутреннее устройство и облегчает атаку.
**Как надо:** держать `debug` выключенным на проде и включать только на среде разработки.

### ❌ `secure => false` при работе по HTTPS
**Почему плохо:** cookie передаются по незащищенному соединению и могут быть перехвачены.
**Как надо:** включать `secure => true` для сайтов на HTTPS.

### ❌ Пустой пароль пользователя базы
**Почему плохо:** база доступна без аутентификации любому, кто может подключиться к серверу.
**Как надо:** задавать надежный пароль и ограничивать доступ к порту БД.

## Чек-лист

- [ ] `debug` выключен на рабочем сайте?
- [ ] `secure => true` задан для сайта на HTTPS?
- [ ] Пароль пользователя базы не пустой?
- [ ] `readonly` соответствует тому, можно ли менять параметр через API?

## Связанные разделы

- @docs/get-started/installation/wizard.md — обычный мастер установки.
- @docs/get-started/installation/distribution-setup.md — загрузка дистрибутива.
- @docs/get-started/directory-structure/bitrix-folder.md — настройки ядра.
