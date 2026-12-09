---
title: "Включение и настройка роутинга"
description: "Как включить роутинг Bitrix через .htaccess или nginx, добавить секцию routing, использовать .settings_extra.php и где размещать файлы маршрутов."
ai_summary: "Роутинг включают перенаправлением несуществующих путей на routing_index.php. Секция routing в .settings.php или .settings_extra.php перечисляет файлы маршрутов. Система подключает сначала /local/routes/, затем /bitrix/routes/. Свои маршруты размещают только в /local/routes/."
tags: [bitrix, routing, htaccess, nginx, settings, routes]
---

# Включение и настройка роутинга

## Описание

Роутинг связывает URL-адреса с обработчиками — функциями или контроллерами. В Bitrix Framework он управляет маршрутизацией запросов, что позволяет создавать гибкие и масштабируемые приложения. Главный модуль поддерживает роутинг с версии 21.400.0.

Чтобы включить роутинг, перенаправьте обработку несуществующих файлов на `routing_index.php`. Для Apache измените файл `.htaccess` в корне сайта: закомментируйте правила `urlrewrite.php` и раскомментируйте правила `routing_index.php`. Для Nginx в секции обработки php добавьте строку `try_files $uri $uri/ /bitrix/routing_index.php;`.

В Docker-окружении роутинг по умолчанию выключен. Чтобы включить его до первого запуска, закомментируйте строки с `urlrewrite.php` и раскомментируйте строки с `routing_index.php` в файле `confs/nginx/conf.d/default.conf` репозитория `env-docker`. Для запущенного сайта внесите те же изменения в `/etc/nginx/conf.d/default.conf` контейнера `nginx` и перезапустите контейнер.

Чтобы система начала обрабатывать маршруты, добавьте секцию `routing` в файл конфигурации `/bitrix/.settings.php`. С версии 24.100.0 можно не изменять основной файл: добавьте секцию `routing` в `/local/.settings_extra.php`. Дополнительный файл загружается после основного и целиком заменяет одноименные секции, поэтому указывайте весь список файлов маршрутов.

Система ищет маршруты по порядку: `/local/routes/web.php`, затем `/bitrix/routes/web.php`. Если есть оба файла, подключается каждый из них. В отличие от файлов настроек, файл маршрутов из `/local/` не заменяет одноименный файл из `/bitrix/`.

## Границы

- Покрывает: включение роутинга через `.htaccess` или nginx, секцию `routing` в `.settings.php` и `.settings_extra.php`, каталоги `/local/routes/` и `/bitrix/routes/`.
- Не покрывает: синтаксис объявления маршрутов и обработчики маршрутов.
- Смежное — `@docs/framework/routing/route-handlers.md`; `@docs/framework/settings/services-and-routing.md`.

## Как выбрать

- Правка основного файла допустима — секция `routing` в `.settings.php`; без правки ядра — `.settings_extra.php`.
- Apache — правила в `.htaccess`; nginx — `try_files` на `routing_index.php`.

## Параметры

- `routing.value.config` — массив имен файлов маршрутов, например `['web.php', 'api.php']`.
- `routing.readonly` — защита секции от изменений.
- `.settings_extra.php` — дополнительный файл настроек.
- `/local/routes/` — директория пользовательских маршрутов.

## Пример

```apache
# закомментированные строки — старая конфигурация через urlrewrite.php
#RewriteCond %{REQUEST_FILENAME} !/bitrix/urlrewrite.php$
#RewriteRule ^(.*)$ /bitrix/urlrewrite.php [L]

# новые правила для роутинга
RewriteCond %{REQUEST_FILENAME} !/bitrix/routing_index.php$
RewriteRule ^(.*)$ /bitrix/routing_index.php [L]
```

```php
'routing' => [
    'value' => [
        'config' => ['web.php'], // Можно добавить другие файлы: 'api.php', 'admin.php'
    ],
    'readonly' => true, // Защищает настройки от изменений
],
```

## Антипаттерны

### ❌ Свои маршруты в `/bitrix/routes/`
**Почему плохо:** эта директория зарезервирована для системы, файлы перезаписываются при обновлениях.
**Как надо:** размещать пользовательские маршруты только в `/local/routes/`.

### ❌ Частичная секция `routing` в `.settings_extra.php`
**Почему плохо:** дополнительный файл целиком заменяет одноименную секцию, поэтому часть файлов маршрутов перестанет подключаться.
**Как надо:** перечислять в дополнительном файле весь список файлов маршрутов.

## Исключения и legacy

- Правила `urlrewrite.php` в `.htaccess` заменяют на `routing_index.php`; старые строки комментируют, а не удаляют бесследно.

## Чек-лист

- [ ] Несуществующие пути перенаправлены на `/bitrix/routing_index.php`?
- [ ] Секция `routing` присутствует в `.settings.php` или `.settings_extra.php`?
- [ ] В `.settings_extra.php` перечислен весь список файлов маршрутов?
- [ ] Пользовательские маршруты лежат только в `/local/routes/`?
- [ ] Версия главного модуля поддерживает роутинг, то есть не ниже 21.400.0?

## Связанные разделы

- @docs/framework/routing/route-handlers.md — обработчики маршрутов.
- @docs/framework/settings/services-and-routing.md — секция `routing`.
- @docs/framework/request-lifecycle/page-structure.md — путь запроса.
