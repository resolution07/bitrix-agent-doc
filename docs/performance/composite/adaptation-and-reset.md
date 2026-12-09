---
title: "Композит: адаптация переменных и сброс кеша"
description: "Перевод серверных переменных в JavaScript при переходе на композит, работа bitrix_sessid_post, сброс кеша через интерфейс, cron и StaticHtmlCache."
ai_summary: "При переходе на композит переменные bitrix_sessid_get, USER_ID, SERVER_TIME и таймзоны заменяют на BX.message. Серверные переменные в шаблонах не используют. Кеш сбрасывают кнопкой, cron_html_pages.php или StaticHtmlCache::deleteAll, а страницу исключают через markNonCacheable."
tags: [bitrix, performance, composite, sessid, cache-reset, javascript]
---

# Композит: адаптация переменных и сброс кеша

## Описание

При переходе на Композитный сайт статическая часть страницы должна быть одинаковой для всех посетителей. Поэтому значения, которые раньше выводились PHP-кодом, переносят в JavaScript и получают через `BX.message`. Аналогично пересматривают работу с сессией и серверными переменными.

## Границы

- Покрывает: замену `bitrix_sessid_get`, `USER_ID`, `SERVER_TIME` и таймзон на `BX.message`, `bitrix_sessid_post`, сброс кеша и `markNonCacheable()`.
- Не покрывает: причины частой перезаписи кеша и настройку динамических зон.
- Смежное — `@docs/performance/composite/cache-rewrite.md`, `@docs/performance/composite/debugging.md`.

## Как выбрать

- Если сброс нужен разово — кнопка «Сбросить кеш» в настройках композита.
- Если нужен регламентный сброс по расписанию — `cron_html_pages.php`.
- Если сброс выполняет код — `StaticHtmlCache::getInstance()->deleteAll()`.

## Параметры

**Переменные для замены.** Замените с PHP на JavaScript переменные `bitrix_sessid_get`, `USER_ID`, `SERVER_TIME`, `SERVER_TZ_OFFSET`, `USER_TZ_OFFSET`, `USER_TZ_AUTO`. Используйте `BX.message`, например для `bitrix_sessid_get` — `BX.message('bitrix_sessid')` или `BX.bitrix_sessid()`.

Данные будут получены с сервера или из локального хранилища, если это не первый визит:

1. Система ищет данные в сообщениях `BX.message`.
2. Если данных нет — проверяет локальное хранилище.
3. Если данных нет нигде, выполняется синхронный запрос, который блокирует выполнение страницы до получения данных.

**Серверные переменные.** Не используйте серверные переменные в шаблонах компонентов, например `$_SERVER['HTTP_USER_AGENT']`. Это может вызвать проблемы, например перезапись HTML-файлов из-за разных контрольных сумм для браузеров. Обрабатывайте такие данные в PHP-коде компонента, а не в шаблоне.

**Функция `bitrix_sessid_post`.** Функция генерирует скрытое поле `hidden` с хешом от `ID` сессии для защиты форм от CSRF-атак. С композитом это невозможно, так как HTML-код кешируется и должен быть одинаковым для всех пользователей. В режиме композита функция возвращает пустое значение `value`, а реальное значение устанавливается через JavaScript. Убедитесь, что форма корректно обрабатывает `bitrix_sessid_post`, иначе формы могут потерять защиту от CSRF.

## Пример

Сброс кеша тремя способами:

1. **Через настройки в продукте** — ссылка *Сбросить кеш* на странице настроек Композитного сайта.
2. **Через cron** — файл `cron_html_pages.php` по пути `/path_to_site/bitrix/modules/main/tools/cron_html_pages.php`. Команда для удаления кеша старше 10 часов:

```bash
php -f /path_to_site/bitrix/modules/main/tools/cron_html_pages.php 10
```

3. **Через API** — метод `\Bitrix\Main\Data\StaticHtmlCache`:

```php
$staticHtmlCache = \Bitrix\Main\Data\StaticHtmlCache::getInstance();
$staticHtmlCache->deleteAll();
```

Отмена композита для страницы:

```php
\Bitrix\Main\Data\StaticHtmlCache::getInstance()->markNonCacheable();
```

## Антипаттерны

### ❌ Ручное удаление папки `/bitrix/html_pages/<domain>/`
**Почему плохо:** это может привести к ошибкам, если до сброса кеша была превышена квота. Если папку уже удалили — очистите файл `/bitrix/html_pages/.enabled`, чтобы сбросить статистику.
**Как надо:** сбрасывать кеш через интерфейс, cron или API.

### ❌ `$_SERVER['HTTP_USER_AGENT']` в шаблоне компонента
**Почему плохо:** для разных браузеров формируется разный HTML, и кеш перезаписывается при каждом переходе между браузерами.
**Как надо:** обрабатывать такие данные в PHP-коде компонента, а не в шаблоне.

## Исключения и legacy

- Серверные переменные вроде `$_SERVER['HTTP_USER_AGENT']` в шаблонах компонентов не используем: переносите обработку в `class.php`.

## Чек-лист

- [ ] `bitrix_sessid_get` в шаблоне заменен на `BX.message('bitrix_sessid')` или `BX.bitrix_sessid()`?
- [ ] Формы с `bitrix_sessid_post` проверены на работу в композите?
- [ ] В шаблоне нет обращений к `$_SERVER` и данным сессии?
- [ ] Кеш сбрасывается через интерфейс, cron или `StaticHtmlCache`, а не удалением папки?
- [ ] Для страницы, которая не должна кешироваться, вызван `markNonCacheable()`?

## Связанные разделы

- @docs/performance/composite/cache-rewrite.md — причины частой перезаписи.
- @docs/performance/composite/debugging.md — отладка композитного кеша.
- @docs/performance/composite/headers-and-errors.md — заголовки и ошибки запросов.
