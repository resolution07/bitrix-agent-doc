---
title: "Миграция на PostgreSQL через командную строку"
description: "Ручная миграция Bitrix на PostgreSQL: создание пользователя и базы, остановка сервисов, mysqldump, конвертация mysql_to_pgsql, импорт дампа и правка .settings.php."
ai_summary: "Ручная миграция выполняется из консоли: создают пользователя и базу PostgreSQL с pgcrypto, останавливают cron и веб-сервер, делают mysqldump, конвертируют его через perfmon/tools/mysql_to_pgsql.php, импортируют дамп, добавляют install_add.sql, правят .settings.php и удаляют модули без поддержки PostgreSQL."
tags: [bitrix, database, postgresql, migration, cli, mysqldump]
---

# Миграция на PostgreSQL через командную строку

## Описание

Ручная миграция выполняется из консоли сервера. Она дает полный контроль над
процессом и позволяет остановить сервисы, чтобы данные не изменялись во время
переноса. Перед началом подготовьте окружение по статье
@docs/database/postgresql/migration.md.

## Границы

- Покрывает: ручную миграцию из консоли — `mysqldump`, `mysql_to_pgsql.php`, `install_add.sql`, правку `.settings.php` и удаление неподдерживаемых модулей.
- Не покрывает: подготовку к миграции и пошаговый мастер.
- Смежное — `@docs/database/postgresql/migration.md`, `@docs/database/postgresql/migration-wizard.md`.

## Как выбрать

- Нужен контроль над шагами и остановка сервисов — ручная миграция из консоли.
- Нужен пошаговый процесс с проверкой требований — мастер миграции.

## Параметры

- `mysqldump` — дамп базы MySQL.
- `perfmon/tools/mysql_to_pgsql.php` — конвертер дампа в PostgreSQL.
- `main/install/pgsql/install_add.sql` — дополнительные функции PostgreSQL.
- `PgsqlConnection` — класс подключения в `.settings.php`.

## Пример

Создание пользователя и базы:

```bash prompt="$"
$ sudo -u postgres createuser bitrix
$ sudo -u postgres psql -c 'grant create on schema public to "bitrix"'
GRANT
$ sudo -u postgres createdb portaldb --owner bitrix --lc-ctype C.UTF-8 --template=template0
$ sudo -u postgres psql -d portaldb -c 'CREATE EXTENSION IF NOT EXISTS pgcrypto'
CREATE EXTENSION
$ sudo -u postgres psql -d portaldb -c 'ALTER USER "bitrix" WITH PASSWORD '\''passwd'\'''
ALTER ROLE
```

Остановка сервисов и дамп:

```bash prompt="$"
$ systemctl stop cron
$ systemctl stop apache2
$ systemctl stop php-fpm
$ systemctl stop nginx
```

```bash prompt="$"
$ mysqldump --opt --skip-extended-insert --hex-blob -u root portaldb > /tmp/mysql_dump.sql
```

Конвертация и импорт:

```bash prompt="$"
$ php -f bitrix/modules/perfmon/tools/mysql_to_pgsql.php -- --mysqldump=/tmp/mysql_dump.sql > /tmp/pgsql_dump.sql
$ less /tmp/pgsql_dump.sql
$ sudo -u www-data psql -b -q --user bitrix -d portaldb -f /tmp/pgsql_dump.sql
$ grep -v 'ALTER TABLE b_group' bitrix/modules/main/install/pgsql/install_add.sql | sudo -u www-data psql -b -q --user bitrix -d portaldb
```

Правка `.settings.php`:

```php
'connections' => [
    'value' => [
        'default' => [
            'className' => '\\Bitrix\\Main\\DB\\PgsqlConnection',
            'host' => 'localhost',
            'database' => 'portaldb',
            'login' => 'bitrix',
            'password' => 'passwd',
            'options' => 2,
            'charset' => 'utf-8',
            'include_after_connected' => '',
        ],
    ],
],
```

Удаление модулей без поддержки PostgreSQL:

```bash prompt="$"
$ for mysql in `ls bitrix/modules/*/install/mysql/install.sql bitrix/modules/*/install/db/mysql/install.sql`;
do
pgsql=`echo $mysql|sed 's#/mysql/#/pgsql/#'`;
test -e $pgsql || sudo -u postgres psql -d portaldb -a -c "delete from b_module where id='`echo $pgsql|cut -d '/' -f 3`'";
done

delete from b_module where id='abtest'
DELETE 0
delete from b_module where id='advertising'
DELETE 0
delete from b_module where id='b24connector'
DELETE 0
delete from b_module where id='biconnector'
DELETE 0
........
```

Запуск сервисов:

```bash prompt="$"
$ systemctl start cron
$ systemctl start apache2
$ systemctl start php-fpm
$ systemctl start nginx
```

## Антипаттерны

### ❌ Конвертация дампа без остановки сервисов

**Почему плохо:** записи, сделанные во время дампа и импорта, теряются или
приводят к рассогласованию данных.
**Как надо:** остановить cron, веб-сервер и PHP-FPM на время переноса.

### ❌ Пропуск `install_add.sql`

**Почему плохо:** без дополнительных функций PostgreSQL часть операций ядра
завершится ошибкой.
**Как надо:** выполнить `main/install/pgsql/install_add.sql` после импорта дампа.

### ❌ Запуск без проверки сконвертированного дампа

**Почему плохо:** конвертер может оставить несовместимые конструкции, и импорт
упадет или создаст некорректную схему.
**Как надо:** просмотреть `/tmp/pgsql_dump.sql` до импорта.

## Чек-лист

- [ ] Перед дампом остановлены cron, веб-сервер и PHP-FPM?
- [ ] После импорта выполнен `install_add.sql`?
- [ ] Сконвертированный дамп просмотрен до импорта?
- [ ] В `.settings.php` указан `PgsqlConnection`?
- [ ] Модули без поддержки PostgreSQL удалены из `b_module`?

## Связанные разделы

- @docs/database/postgresql/migration.md — подготовка к миграции.
- @docs/database/postgresql/migration-wizard.md — миграция через мастер.
- @docs/advanced/backup/overview-and-storage.md — резервное копирование проекта.
