---
title: "Миграция на PostgreSQL через мастер"
description: "Пошаговая миграция Bitrix на PostgreSQL мастером bitrix:perfon.pgsql: проверка требований, создание базы, подключение в .settings.php и копирование данных."
ai_summary: "Мастер «Миграция в PostgreSQL» запускают из списка мастеров. Он проверяет требования, позволяет создать базу, добавляет подключение default_pgsql в .settings.php, копирует таблицы при закрытом сайте и в конце требует переименовать default в default_mysql, а default_pgsql в default."
tags: [bitrix, database, postgresql, migration, wizard, settings]
---

# Миграция на PostgreSQL через мастер

## Описание

Мастер выполняет пошаговую миграцию данных из MySQL в PostgreSQL. Запуск:
*Рабочий стол > Настройки > Настройки продукта > Список мастеров*, мастер
*Миграция в PostgreSQL* `bitrix:perfon.pgsql`.

Мастер проверяет минимальные требования, помогает создать базу и пользователя,
добавляет подключение в `/bitrix/.settings.php` и копирует таблицы. На время
копирования сайт закрыт от посетителей.

## Границы

- Покрывает: мастер `bitrix:perfon.pgsql`, проверку требований, создание базы, подключение `default_pgsql` и копирование таблиц.
- Не покрывает: подготовку окружения и ручную миграцию из консоли.
- Смежное — `@docs/database/postgresql/migration.md`, `@docs/database/postgresql/migration-cli.md`.

## Параметры

- Логин и пароль администратора — для создания пользователя и базы.
- Имя пользователя, пароль и база данных для миграции.
- Подключение `default_pgsql` в секции `connections`.

## Пример

Блок подключения, который появляется в `.settings.php`:

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => '\\Bitrix\\Main\\DB\\MysqliConnection',
            'host' => 'localhost',
            'database' => 'cp',
            'login' => 'cp',
            'password' => 'cp',
            'options' => 2,
            'charset' => 'utf8',
            'include_after_connected' => '',
        ],
        'default_pgsql' => [
            'className' => '\\Bitrix\\Main\\DB\\PgsqlConnection',
            'host' => 'localhost',
            'database' => 'portal',
            'login' => 'bitrix',
            'password' => 'passwd',
            'options' => 2,
            'charset' => 'utf-8',
            'include_after_connected' => '',
        ],
    ],
    'readonly' => true,
]
```

После копирования переименуйте подключения в разделе `connections`:
`default` в `default_mysql`, `default_pgsql` в `default`. Миграция через мастер
завершена. Сайт для доступа откроется автоматически после завершения миграции.

## Антипаттерны

### ❌ Запуск мастера с установленными модулями без поддержки PostgreSQL

**Почему плохо:** мастер проверяет минимальные требования; такие модули нужно
деинсталлировать до запуска, иначе миграция не начнется.
**Как надо:** удалить неподдерживаемые модули на странице «Управление модулями»
до запуска мастера.

### ❌ Забыть переименовать подключения после копирования

**Почему плохо:** сайт продолжит использовать MySQL-подключение `default`, и
все изменения пойдут в старую базу.
**Как надо:** переименовать `default` в `default_mysql`, а `default_pgsql` в
`default`.

## Чек-лист

- [ ] Модули без поддержки PostgreSQL удалены до запуска мастера?
- [ ] После копирования `default` переименован в `default_mysql`, а `default_pgsql` — в `default`?
- [ ] На время копирования сайт закрыт для посетителей?
- [ ] Подключение `default_pgsql` присутствует в `connections`?
- [ ] Монитор производительности обновлен до 24.0.0 или выше?

## Связанные разделы

- @docs/database/postgresql/migration.md — подготовка к миграции.
- @docs/database/postgresql/migration-cli.md — миграция через командную строку.
- @docs/database/postgresql/module-support.md — поддержка PostgreSQL модулями.
