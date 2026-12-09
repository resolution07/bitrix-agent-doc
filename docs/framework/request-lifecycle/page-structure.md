---
title: "Структура страницы и путь запроса"
description: "Как HTTP-запрос попадает в Bitrix: физические файлы, urlrewrite.php, routing_index.php и AJAX-точка входа, а также три части страницы — пролог, тело и эпилог."
ai_summary: "Веб-сервер отдает статику и существующие PHP-файлы напрямую, а неизвестные пути направляет в urlrewrite.php или routing_index.php. AJAX-контроллеры вызываются через /bitrix/services/main/ajax.php. Страница состоит из пролога, тела и эпилога."
tags: [bitrix, request-lifecycle, routing, prolog, page-structure]
---

# Структура страницы и путь запроса

## Описание

HTTP-запрос проходит путь от браузера до сервера и обратно. Bitrix Framework получает запрос, определяет, как его обработать, и запускает жизненный цикл страницы.

Веб-сервер принимает HTTP-запрос, который содержит метод, путь к ресурсу, версию протокола и другие заголовки. Настройки веб-сервера и путь запроса определяют, какой PHP-файл обработает запрос.

Если запрашиваемый PHP-файл существует, сервер передает его на выполнение напрямую. Так работают физические страницы сайта и отдельные PHP-обработчики. Статические файлы сервер отдает без запуска PHP. Если запрашиваемый путь не соответствует существующему файлу или каталогу, сервер направляет запрос в `/bitrix/urlrewrite.php` или `/bitrix/routing_index.php` в зависимости от настроек. Первый файл обрабатывает правила перезаписи адресов, второй запускает роутинг.

AJAX-контроллеры вызываются через `/bitrix/services/main/ajax.php`. Эта точка входа запускает нужный контроллер без роутинга, шапки и подвала сайта.

После того как запрос направлен на конкретную страницу, начинается ее жизненный цикл. Страница в Bitrix Framework — это PHP-файл, который состоит из трех частей: header — пролог, workarea — тело страницы, footer — эпилог.

Если нужна страница без шаблона сайта, например AJAX-обработчик, достаточно подключить только служебные части пролога и эпилога.

## Границы

- Покрывает: путь HTTP-запроса — физические файлы, `urlrewrite.php`, `routing_index.php`, AJAX-точку `ajax.php`, три части страницы.
- Не покрывает: события и порядок шагов пролога и эпилога.
- Смежное — `@docs/framework/request-lifecycle/prolog-before.md`, `@docs/framework/request-lifecycle/prolog-after.md`.

## Как выбрать

- Публичная страница — `header.php` и `footer.php` с шаблоном сайта.
- Обработчик без шаблона — `prolog_before.php` и `epilog_after.php`.
- Нужны ЧПУ — правила в `urlrewrite.php` или роутинг через `routing_index.php`.

## Параметры

- `/bitrix/header.php` — визуальный пролог с шапкой сайта.
- `/bitrix/footer.php` — визуальный эпилог с подвалом.
- `/bitrix/modules/main/include/prolog_before.php` — служебная часть пролога.
- `/bitrix/modules/main/include/epilog_after.php` — служебная часть эпилога.
- `/bitrix/services/main/ajax.php` — точка входа AJAX-контроллеров.

## Пример

```php
<?php require($_SERVER['DOCUMENT_ROOT'].'/bitrix/header.php'); ?>
        #WORK_AREA#
<?php require($_SERVER['DOCUMENT_ROOT'].'/bitrix/footer.php'); ?>
```

```php
<?php require($_SERVER['DOCUMENT_ROOT'].'/bitrix/modules/main/include/prolog_before.php'); ?>
        #WORK_AREA#
<?php require($_SERVER['DOCUMENT_ROOT'].'/bitrix/modules/main/include/epilog_after.php'); ?>
```

## Антипаттерны

### ❌ Подключение только `prolog_before.php` для публичной страницы
**Почему плохо:** страница останется без шапки, подвала и шаблона сайта, а редакторские области не будут работать.
**Как надо:** для публичных страниц подключать `header.php` и `footer.php`, а служебные части использовать только для обработчиков без шаблона.

### ❌ Изменение системного `routing_index.php`
**Почему плохо:** это общий обработчик маршрутов, изменения затронут все страницы и потеряются при обновлении.
**Как надо:** настраивать маршруты в `/local/routes/`.

## Чек-лист

- [ ] Публичная страница подключает `header.php` и `footer.php`?
- [ ] Служебные части пролога используются только для обработчиков без шаблона?
- [ ] Системный `/bitrix/routing_index.php` не изменялся?
- [ ] Пользовательские маршруты лежат в `/local/routes/`?
- [ ] AJAX-контроллеры вызываются через `/bitrix/services/main/ajax.php`?

## Связанные разделы

- @docs/framework/routing/routing-setup.md — включение роутинга.
- @docs/framework/request-lifecycle/prolog-before.md — служебная часть пролога.
- @docs/framework/request-lifecycle/prolog-after.md — эпилог и завершение запроса.
