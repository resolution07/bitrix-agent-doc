---
title: "Многосайтовость на разных доменах"
description: "Настройка сайтов на разных доменах: отдельные папки, символические ссылки на bitrix/upload/local, служебные файлы, виртуальные хосты и сортировка."
ai_summary: "В режиме разных доменов ядро ставят в папку первого сайта, а остальные получают символические ссылки на bitrix, upload и local. Копировать эти папки нельзя. Для каждого сайта настраивается виртуальный хост, а для поддомена — меньшая сортировка."
tags: [bitrix, multisite, symlinks, apache, vhosts]
---

# Многосайтовость на разных доменах

## Описание

Режим применяют, когда сайты должны быть доступны по разным адресам. Например, `company.ru` — корпоративный сайт, `shop.company.ru` — интернет-магазин.

**Установить систему и создать папки:**

1. Создайте отдельную папку для каждого сайта: `/var/www/site-main/` и `/var/www/site-shop/`.
2. Установите Bitrix Framework в папку первого сайта — `/var/www/site-main/`.

**Настроить сайты:** отредактируйте основной сайт (Папка сайта `/`, Доменное имя `company.ru`, путь `/var/www/site-main/`, URL `company.ru`), затем добавьте второй сайт (ID `s2`, Доменное имя `shop.company.ru`, Папка сайта `/`, путь `/var/www/site-shop/`, URL `shop.company.ru`).

## Границы

- Покрывает: режим разных доменов — отдельные папки сайтов, символические ссылки на `bitrix`, `upload`, `local`, служебные файлы, виртуальные хосты Apache и сортировку поддомена.
- Не покрывает: режим одного домена и сквозную авторизацию между доменами.
- Смежное — `@docs/advanced/multisite/setup-same-domain.md`; авторизация между доменами — `@docs/advanced/multisite/user-sessions.md`.

## Как выбрать

- Общие папки удобно держать в одном каталоге — вынесите `bitrix`, `upload`, `local` в `/var/www/shared/` и ставьте ссылки из каждого сайта.
- Сайты не должны делить общий каталог — ставьте символические ссылки напрямую из корня второго сайта.
- Сайту нужны свои `php_interface` и `templates` — задайте `BX_PERSONAL_ROOT` в `.htaccess`.

## Параметры

Символические ссылки указывают на фактическое расположение общих папок. Не копируйте папки `/bitrix/`, `/upload/`, `/local/` — это вызывает проблемы при обновлении и нарушает лицензию на продукт.

Служебные файлы второго сайта:

- `.htaccess` — маршрутизация и правила доступа; без него страницы могут отдавать 404.
- `404.php` — страница ошибки 404.
- `.access.php` — ограничение доступа к публичной части, например `<?php $PERM["/"]["*"]="R"; ?>`.

## Пример

Вариант 1 — общий каталог:

```bash prompt="$"
$ mkdir /var/www/shared
```

```bash prompt="$"
$ mv /var/www/site-main/bitrix /var/www/shared/bitrix
$ mv /var/www/site-main/upload /var/www/shared/upload
$ mv /var/www/site-main/local /var/www/shared/local
```

```bash prompt="$"
$ ln -s /var/www/shared/bitrix /var/www/site-main/bitrix
$ ln -s /var/www/shared/upload /var/www/site-main/upload
$ ln -s /var/www/shared/local /var/www/site-main/local
```

```bash prompt="$"
$ ln -s /var/www/shared/bitrix /var/www/site-shop/bitrix
$ ln -s /var/www/shared/upload /var/www/site-shop/upload
$ ln -s /var/www/shared/local /var/www/site-shop/local
```

Проверьте, что веб-сервер имеет права на запись в `/var/www/shared/`. Разместите уникальные файлы второго сайта в `/var/www/site-shop/`.

Вариант 2 — ссылки напрямую из корня второго сайта. Скрипт `symlink.php` предназначен для однократного запуска из CLI и удаляется сразу после проверки ссылок.

Виртуальные хосты Apache:

```apache
<VirtualHost *:80>
  DocumentRoot "/var/www/site-main"
  ServerName company.ru
  ServerAlias *.company.ru
</VirtualHost>

<VirtualHost *:80>
  DocumentRoot "/var/www/site-shop"
  ServerName shop.company.ru
</VirtualHost>
```

Для разных IP-адресов укажите их вместо `*`:

```apache
<VirtualHost 192.168.0.1:80>
  ServerName company.ru
  DocumentRoot "/var/www/site-main"
</VirtualHost>

<VirtualHost 192.168.0.2:80>
  ServerName shop.company.ru
  DocumentRoot "/var/www/site-shop"
</VirtualHost>
```

Отдельный путь к `php_interface` и `templates` без доступа к `httpd.conf` задается через `BX_PERSONAL_ROOT` в `.htaccess`:

```apache
SetEnv BX_PERSONAL_ROOT /bitrix_personal
```

Если один сайт работает на поддомене другого, укажите для поддомена меньшее значение сортировки: `shop.company.ru` — `400`, `company.ru` — `500`.

Особенности режима: добавьте второй домен в список разрешенных на странице *Настройки > Проактивная защита > Хосты/домены*. HTML-кеширование в этом режиме не работает — используйте Композитный сайт.

## Антипаттерны

### ❌ Копирование `bitrix`, `upload`, `local` вместо ссылок
```bash prompt="$"
$ cp -r /var/www/site-main/bitrix /var/www/site-shop/bitrix
```
**Почему плохо:** копии расходятся при обновлениях, занимают место и нарушают лицензию на продукт.
**Как надо:** создавать символические ссылки `ln -s` на общие папки.

### ❌ Оставленный `symlink.php` в корне сайта
**Почему плохо:** служебный скрипт доступен из веб-корня и может быть использован повторно.
**Как надо:** запускать только из CLI и сразу удалять файл после проверки ссылок.

## Чек-лист

- [ ] Папки `bitrix`, `upload`, `local` подключены ссылками `ln -s`, а не скопированы?
- [ ] Скрипт `symlink.php` удален из веб-корня после проверки ссылок?
- [ ] У второго сайта есть `.htaccess`, `404.php` и `.access.php`?
- [ ] Для поддомена задана меньшая сортировка, чем у основного сайта?
- [ ] Второй домен добавлен в список разрешенных Хосты/домены проактивной защиты?

## Связанные разделы

- @docs/advanced/multisite/setup-same-domain.md — режим одного домена.
- @docs/advanced/multisite/user-sessions.md — сквозная авторизация между доменами.
- @docs/advanced/backup/multisite-and-troubleshooting.md — резервное копирование при многосайтовости.
