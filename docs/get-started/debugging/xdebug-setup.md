---
title: "Настройка Xdebug в Docker и BitrixVM"
description: "Включение Xdebug в Docker-окружении env-docker и BitrixVM: xdebug.ini, volume, extra_hosts, client_host, idekey и сопоставление путей в IDE."
ai_summary: "В Docker xdebug.ini подключают томом через docker-compose.override.yml, задают start_with_request=trigger, client_host=host.docker.internal и port 9003. В BitrixVM переименовывают /etc/php.d/xdebug.ini.disabled и перезапускают PHP-FPM. В IDE сопоставляют корень проекта с /opt/www или /home/bitrix/www."
tags: [bitrix, get-started, debugging, xdebug, docker, bitrixvm]
---

# Настройка Xdebug в Docker и BitrixVM

## Описание

Xdebug — расширение PHP для пошаговой отладки. Оно позволяет остановить выполнение скрипта в нужной строке и посмотреть значения переменных в IDE без вызовов `echo` и `var_dump`.

Расширение входит в состав официального Docker-окружения и виртуальной машины BitrixVM. Для отладки включите расширение и настройте подключение к IDE.

## Границы

- Покрывает: включение Xdebug в Docker-окружении `env-docker` и BitrixVM, файл `xdebug.ini`, `client_host`, `client_port=9003`, `idekey`, `max_nesting_level`.
- Не покрывает: особенности отладки кеша, AJAX и cron-скриптов; запуск самого Docker-окружения.
- Отладка кеша и AJAX — `@docs/get-started/debugging/xdebug-bitrix-specifics.md`; Docker-окружение — `@docs/get-started/installation/docker.md`.

## Как выбрать

- Xdebug нужен в Docker — подключить `xdebug.ini` томом через `docker-compose.override.yml`.
- Docker работает в Linux — добавить `extra_hosts` с `host.docker.internal:host-gateway`.
- Xdebug нужен в BitrixVM — переименовать `/etc/php.d/xdebug.ini.disabled` и перезапустить PHP-FPM.
- Отладка не должна влиять на все запросы — задать `start_with_request=trigger`.

## Параметры

- `xdebug.mode=debug` — включает режим пошаговой отладки.
- `xdebug.start_with_request=trigger` — отладка запускается по триггеру, а не на каждом запросе.
- `xdebug.client_host` — адрес компьютера с IDE.
- `xdebug.client_port=9003` — порт, на котором IDE принимает подключения.
- `xdebug.idekey=PHPSTORM` — ключ сессии отладки.
- `xdebug.max_nesting_level=512` — глубина стека; ядро Bitrix Framework дает глубокий стек вызовов, значений по умолчанию может не хватить.

## Пример

**Docker-окружение.** Расширение `xdebug` уже входит в образ `bitrix24/php`, но по умолчанию отключено. Чтобы сохранить настройки при пересборке контейнера, задайте их в отдельном файле и подключите как том.

```ini
zend_extension=xdebug.so

xdebug.mode=debug
xdebug.start_with_request=trigger
xdebug.client_host=host.docker.internal
xdebug.client_port=9003
xdebug.idekey=PHPSTORM

# ядро Bitrix Framework дает глубокий стек вызовов,
# значения по умолчанию может не хватить
xdebug.max_nesting_level=512
```

Файл `docker-compose.override.yml` рядом с `docker-compose.yml` из репозитория `env-docker`:

```yaml
services:
  php:
    volumes:
      - ./xdebug.ini:/usr/local/etc/php/conf.d/zz-xdebug.ini:ro
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

Перезапустите контейнеры командой `docker compose up -d` и проверьте подключение расширения командой `docker compose exec php php -v`. В выводе должна появиться строка с Xdebug. В настройках IDE сопоставьте корень проекта на локальной машине с папкой сайта в контейнере — `/opt/www`.

Директива `extra_hosts` нужна в Linux, где имя `host.docker.internal` не определяется автоматически. В macOS и Windows эту строку можно не указывать.

**BitrixVM.** Расширение уже установлено, файл конфигурации находится в `/etc/php.d/` и по умолчанию отключен.

1. Подключитесь к машине по SSH под пользователем `root`.
2. Переименуйте файл конфигурации: `mv /etc/php.d/xdebug.ini.disabled /etc/php.d/xdebug.ini`.
3. Укажите в `xdebug.client_host` IP-адрес компьютера с IDE в той же сети, что и виртуальная машина.
4. Перезапустите PHP-FPM командой `/etc/init.d/php-fpm restart`.
5. В настройках IDE сопоставьте корень проекта с папкой сайта на виртуальной машине — `/home/bitrix/www`.

## Антипаттерны

### ❌ Xdebug, оставленный включенным на рабочем сервере
**Почему плохо:** расширение может снижать производительность PHP, даже когда отладка не запущена.
**Как надо:** включать Xdebug только на среде разработки и отключать после отладки.

### ❌ `xdebug.start_with_request=yes` в общем окружении
**Почему плохо:** каждый запрос пытается подключиться к IDE и ждет таймаут, если IDE не запущена.
**Как надо:** использовать режим `trigger` и запускать отладку по запросу.

## Чек-лист

- [ ] `xdebug.mode=debug` задан в конфигурации?
- [ ] `xdebug.start_with_request` равен `trigger`, а не `yes`?
- [ ] `xdebug.client_host` указывает на компьютер с IDE?
- [ ] `xdebug.max_nesting_level` увеличен до 512?
- [ ] Корень проекта сопоставлен с `/opt/www` или `/home/bitrix/www`?

## Связанные разделы

- @docs/get-started/debugging/xdebug-bitrix-specifics.md — отладка кеша, AJAX, агентов и cron.
- @docs/get-started/installation/docker.md — Docker-окружение.
- @docs/performance/caching/overview.md — уровни кеширования.
