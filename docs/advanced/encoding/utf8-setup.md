---
title: "Настройка UTF-8 в проекте"
description: "Чек-лист UTF-8 для Bitrix: php.ini и mbstring, utf_mode в .settings.php, соединение с БД, файлы проекта, почта и экспорт."
ai_summary: "Для корректной работы проекта UTF-8 должен быть настроен в PHP, конфигурации ядра, базе данных, файлах и обмене. Параметр utf_mode в .settings.php должен быть включен, соединение MySQL — utf8/utf8mb3/utf8mb4, файлы — UTF-8 без BOM."
tags: [bitrix, encoding, utf8, php, mysql, configuration]
---

# Настройка UTF-8 в проекте

## Описание

Для корректной работы проекта используйте UTF-8 в окружении, конфигурации, базе данных, файлах и обмене с внешними системами.

Параметр `utf_mode` в `.settings.php` должен быть включен для проекта в UTF-8:

```php
'utf_mode' => [
    'value' => true,
    'readonly' => true,
],
```

Этот параметр проверяет мастер конвертации в UTF-8. Он не подменяет региональные настройки сайта и языка: после загрузки ядра кодировка текущего контекста все равно берется из объекта `Culture`.

Не проверяйте кодировку проекта по одному признаку: настройки PHP, конфигурация ядра, региональные настройки и подключение к базе данных должны быть согласованы между собой.

## Границы

- Покрывает: чек-лист UTF-8 — `php.ini` и `mbstring`, `utf_mode`, соединение с БД и `after_connect_d7.php`, файлы проекта, почту и экспорт, `client_encoding` PostgreSQL.
- Не покрывает: уровни кодировки и порядок загрузки ядра, мастер конвертации проекта.
- Смежное — `@docs/advanced/encoding/utf8-levels.md`, `@docs/advanced/encoding/convert-project.md`.

## Параметры

**PHP:**

- В `php.ini` задано `default_charset = "UTF-8"`.
- Внутренняя кодировка `mb_internal_encoding()` равна `UTF-8`.

**Конфигурация ядра:**

- В `/bitrix/.settings.php` включена секция `'utf_mode' => ['value' => true, 'readonly' => true]`.
- `Application::getInstance()->getContext()->getCulture()->getCharset()` возвращает `UTF-8`.
- В `/bitrix/php_interface/dbconn.php` нет настроек для однобайтовых кодировок, например `setlocale(LC_ALL, 'ru_RU.CP1251')` или `mb_internal_encoding('Windows-1251')`.

**База данных:**

- Кодировка соединения с БД соответствует UTF-8.
- Для MySQL `character_set_connection` и `character_set_results` должны быть `utf8`, `utf8mb3` или `utf8mb4`, а collation — соответствовать выбранной кодировке.
- Кодировка базы, таблиц и текстовых полей совпадает с кодировкой соединения.
- В `after_connect.php` и `after_connect_d7.php` нет команд, переключающих соединение в однобайтовую кодировку.

**Файлы проекта:** PHP, HTML, JavaScript, CSS, YAML, JSON, языковые файлы и шаблоны сохранены в UTF-8 без BOM.

**Почта и экспорт:** в заголовках писем, CSV, XML и других файлов указан `charset=UTF-8`, если формат требует явного указания кодировки.

## Пример

Секция подключения к базе данных в `/bitrix/.settings.php`:

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class,
            'host' => 'localhost',
            'database' => 'bx',
            'login' => 'db_user',
            'password' => '***',
            'charset' => 'utf8mb4',
        ],
    ],
],
```

Для `\Bitrix\Main\DB\MysqliConnection` ключ `charset` передается в `mysqli::set_charset()`. В новых установках обычно используется `utf8mb4`.

Новая установка MySQL добавляет команду в `after_connect_d7.php`:

```php
<?php
$this->queryExecute("SET NAMES 'utf8mb4' COLLATE 'utf8mb4_unicode_ci'");
```

Для PostgreSQL проверяйте `client_encoding`: для UTF-8-соединения значение должно быть `UTF8`.

## Антипаттерны

### ❌ Смена кодировки БД через `ALTER TABLE` без проверки данных
```sql
-- ПЛОХО
ALTER TABLE b_iblock_element CONVERT TO CHARACTER SET utf8mb4;
```
**Почему плохо:** в сериализованных строках PHP хранит длину строки в байтах. После некорректной конвертации такие значения перестают читаться.
**Как надо:** конвертировать базу мастером и только после проверки сериализованных данных на тестовой копии.

## Чек-лист

- [ ] `default_charset` и `mb_internal_encoding()` равны UTF-8?
- [ ] `utf_mode` включен с `readonly => true`?
- [ ] `charset` соединения — `utf8`, `utf8mb3` или `utf8mb4` и совпадает с кодировкой таблиц?
- [ ] В `after_connect.php` и `after_connect_d7.php` нет команд смены кодировки?
- [ ] Файлы сохранены в UTF-8 без BOM, а письма и CSV содержат `charset=UTF-8`?

## Связанные разделы

- @docs/advanced/encoding/utf8-levels.md — уровни кодировки и `Culture`.
- @docs/advanced/encoding/convert-project.md — мастер конвертации.
- @docs/advanced/backup/overview-and-storage.md — резервное копирование перед изменениями.
