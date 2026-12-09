---
title: "Docker-окружение для разработки"
description: "Официальное Docker-окружение env-docker: клонирование репозитория, пароли MySQL и PostgreSQL, секрет Push-сервера, запуск контейнеров и bitrixsetup.php."
ai_summary: "Контейнерное окружение на базе Docker используют для тестирования и разработки. Клонируют env-docker, задают MYSQL_ROOT_PASSWORD, POSTGRES_PASSWORD и секрет Push в .env-файлах, запускают docker compose up -d, затем скачивают bitrixsetup.php в /opt/www контейнера php."
tags: [bitrix, get-started, installation, docker, env-docker, development]
---

# Docker-окружение для разработки

## Описание

Контейнерное окружение для Битрикс — решение на базе технологий Docker, которое позволяет быстро настроить среду для тестирования и разработки. Официальный репозиторий и подробная документация по проекту находятся на GitHub в проекте `bitrix-tools/env-docker`.

## Границы

- Покрывает: Docker-окружение `env-docker` — клонирование, пароли `.env_mysql` и `.env_postgresql`, секрет Push, `docker compose up -d` и `bitrixsetup.php` в `/opt/www`.
- Не покрывает: установку BitrixEnv на сервер и установку дистрибутива продукта.
- Установка дистрибутива — `@docs/get-started/installation/distribution-setup.md`; отладка в Docker — `@docs/get-started/debugging/xdebug-setup.md`.

## Как выбрать

- Доступ к сайту из браузера — открывать по IP-адресу компьютера или домену, а не по `localhost`.
- Нужно сохранить настройки контейнера — подключать файлы томами через `docker-compose.override.yml`.

## Параметры

- `MYSQL_ROOT_PASSWORD` — пароль пользователя `root` MySQL в файле `.env_mysql`.
- `POSTGRES_PASSWORD` — пароль пользователя `postgres` PostgreSQL в файле `.env_postgresql`.
- `.env_push` — файл с секретным ключом для Push-сервера.
- `docker compose up -d` — запуск контейнеров.
- `docker compose exec --user=bitrix php sh` — вход в консоль контейнера `php`.
- `/opt/www` — корневая папка сайта внутри контейнера.

## Пример

1. Склонируйте официальный репозиторий `env-docker`:

```bash prompt="$"
# перейдите в папку проекта
$ cd my-project

# склонируйте репозиторий
$ git clone https://github.com/bitrix-tools/env-docker.git
```

2. Настройте обязательные параметры перед запуском в папке `env-docker`: задайте пароль root MySQL в `MYSQL_ROOT_PASSWORD` файла `.env_mysql`, пароль `postgres` в `POSTGRES_PASSWORD` файла `.env_postgresql` и укажите секретный ключ для Push-сервера в файле `.env_push`.

3. Запустите контейнеры:

```bash prompt="$"
$ cd ./env-docker
$ docker compose up -d
```

4. Скачайте скрипт `bitrixsetup.php` в корневую папку сайта `/opt/www` внутри контейнера `php`:

```bash prompt="$"
# войдите в sh-консоль контейнера php под пользователем bitrix
$ docker compose exec --user=bitrix php sh

# перейдите в папку сайта
$ cd /opt/www/

# скачайте скрипт для установки продукта
$ wget https://www.1c-bitrix.ru/download/scripts/bitrixsetup.php
```

5. Откройте в браузере адрес `http://10.0.1.119:8588/bitrixsetup.php`. Замените `10.0.1.119` на IP-адрес компьютера, где запущено Docker-окружение, в локальной сети. Можно использовать домен, который указывает на этот компьютер.

6. Следуйте инструкциям мастера установки.

## Антипаттерны

### ❌ `localhost` или `127.0.0.1` для доступа к сайту
**Почему плохо:** это прямое требование README `env-docker`: контейнеры и продукты Bitrix рассчитаны на обращение по сетевому адресу, а не по loopback.
**Как надо:** открывать сайт по IP-адресу компьютера в локальной сети или по домену, указывающему на него.

### ❌ Пароли, оставленные по умолчанию
**Почему плохо:** окружение с известными паролями базы и Push-сервера доступно любому в той же сети.
**Как надо:** генерировать уникальные пароли и ключ по инструкциям репозитория.

### ❌ Правка конфигурации внутри контейнера
**Почему плохо:** изменения теряются при пересоздании контейнера.
**Как надо:** подключать конфигурационные файлы томами через `docker-compose.override.yml`.

## Чек-лист

- [ ] Заданы `MYSQL_ROOT_PASSWORD`, `POSTGRES_PASSWORD` и секрет Push?
- [ ] Сайт открыт по сетевому IP или домену, а не по `localhost`?
- [ ] `bitrixsetup.php` скачан в `/opt/www` внутри контейнера `php`?
- [ ] Конфигурация подключена томами, а не изменена внутри контейнера?

## Связанные разделы

- @docs/get-started/installation/environment-options.md — варианты окружения.
- @docs/get-started/installation/distribution-setup.md — установка дистрибутива.
- @docs/get-started/debugging/xdebug-setup.md — отладка в Docker.
