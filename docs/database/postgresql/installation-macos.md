---
title: "Установка PostgreSQL на macOS"
description: "Установка PostgreSQL на macOS через Homebrew для локального окружения: запуск сервиса, создание пользователя и базы, pgcrypto и настройка pg_hba.conf."
ai_summary: "PostgreSQL на macOS ставят через Homebrew: brew install postgresql@16, добавляют bin в PATH и запускают brew services. Затем создают пользователя и базу, выдают GRANT CREATE на схему public, включают pgcrypto, задают пароль. При ошибке Ident authentication в pg_hba.conf включают аутентификацию по паролю."
tags: [bitrix, database, postgresql, macos, homebrew, installation]
---

# Установка PostgreSQL на macOS

## Описание

PostgreSQL на macOS можно установить через Homebrew для локального окружения или
тестового контура перед миграцией проекта с MySQL на PostgreSQL. Перед
установкой проверьте, что Homebrew установлен и доступен в текущем терминале.

## Границы

- Покрывает: установку PostgreSQL на macOS через Homebrew, создание пользователя и базы, `pgcrypto` и `pg_hba.conf`.
- Не покрывает: подготовку к миграции и подключение `PgsqlConnection`.
- Смежное — `@docs/database/postgresql/migration.md`, `@docs/database/configuration/connection-settings.md`.

## Параметры

- `postgresql@16` — версия PostgreSQL; Homebrew создаст кластер с кодировкой
  UTF-8 в `$HOMEBREW_PREFIX/var/postgresql@16`.
- `www-data` — пример пользователя и базы; замените на параметры проекта.
- `pgcrypto` — расширение, необходимое для работы продукта.
- `pg_hba.conf` — файл аутентификации подключений.

## Пример

```bash prompt="$"
$ brew install postgresql@16
```

```bash prompt="$"
$ export PATH="$(brew --prefix postgresql@16)/bin:$PATH"
```

```bash prompt="$"
$ brew services start postgresql@16
$ brew services list
```

Конфигурация базы:

```bash prompt="$"
$ createuser www-data
$ createdb www-data --owner www-data --encoding=UTF8
$ psql -d www-data -c 'GRANT CREATE ON SCHEMA public TO "www-data";'
$ psql -d www-data -c 'CREATE EXTENSION IF NOT EXISTS pgcrypto;'
$ psql postgres -c 'ALTER USER "www-data" WITH PASSWORD '\''passwd'\'';'
$ psql --username www-data --dbname www-data --host localhost
```

Если при соединении из PHP возникла ошибка `Ident authentication error...`,
разрешите аутентификацию по паролю в `pg_hba.conf`:

```bash prompt="$"
$ psql postgres -c 'SHOW hba_file;'
```

```text
# IPv4 local connections:
host    all             all             127.0.0.1/32            password
# IPv6 local connections:
host    all             all             ::1/128                 password
```

```bash prompt="$"
$ brew services restart postgresql@16
```

## Антипаттерны

### ❌ Пропуск `GRANT CREATE ON SCHEMA public`

**Почему плохо:** пользователь не сможет создавать таблицы и другие объекты в
схеме `public`, и установка продукта завершится ошибкой.
**Как надо:** выдать право `CREATE` на схему `public` созданному пользователю.

### ❌ Пропуск расширения `pgcrypto`

**Почему плохо:** функции шифрования и генерации значений PostgreSQL будут
недоступны.
**Как надо:** выполнить `CREATE EXTENSION IF NOT EXISTS pgcrypto`.

### ❌ Правка `pg_hba.conf` без перезапуска сервиса

**Почему плохо:** изменения не применяются, и ошибка аутентификации сохраняется.
**Как надо:** перезапустить сервис через `brew services restart`.

## Чек-лист

- [ ] Пользователю выдано право `CREATE` на схему `public`?
- [ ] Расширение `pgcrypto` установлено?
- [ ] Кластер создан с кодировкой UTF-8?
- [ ] Для ошибки `Ident authentication` в `pg_hba.conf` выбран метод `password`?
- [ ] После правки `pg_hba.conf` сервис перезапущен?

## Связанные разделы

- @docs/database/postgresql/migration.md — подготовка к миграции.
- @docs/database/configuration/connection-settings.md — подключение `PgsqlConnection`.
- @docs/database/postgresql/migration-cli.md — ручная миграция.
