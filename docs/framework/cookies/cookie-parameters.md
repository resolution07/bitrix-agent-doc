---
title: "Параметры cookie: домен, срок, SameSite"
description: "Методы set* и get* класса Web\\Cookie: домен, срок действия, HttpOnly, имя, путь, Secure, значение и SameSite, а также настройки секции cookies."
ai_summary: "Методы set*() меняют параметры cookie, get*() возвращают текущие значения. setExpires() принимает Unix timestamp, 0 — сессионная cookie. SameSite задают константами SAME_SITE_NONE, SAME_SITE_LAX, SAME_SITE_STRICT. Значения по умолчанию настраиваются секцией cookies."
tags: [bitrix, cookies, samesite, httponly, secure, settings]
---

# Параметры cookie: домен, срок, SameSite

## Описание

В примерах ниже `$cookie` — объект `Bitrix\Main\Web\Cookie`. Методы `set*()` меняют параметры этого объекта, а соответствующие `get*()` возвращают их текущие значения. После настройки добавьте cookie в ответ через `addCookie()`.

**Домен.** `setDomain()` принимает имя домена без порта. `getDomain()` возвращает установленный домен или домен, найденный в настройках сайтов. Если подходящего домена нет, метод возвращает пустую строку.

**Срок действия.** `setExpires()` принимает время истечения в формате Unix timestamp. `getExpires()` возвращает его как целое число. Значение `0` означает сессионную cookie.

**Доступность из JavaScript.** `setHttpOnly()` принимает `true` или `false`. При `HttpOnly = true` браузер отправляет cookie в подходящих HTTP- и HTTPS-запросах, но JavaScript не может прочитать ее через `document.cookie`.

**Имя.** `setName()` принимает новое имя без автоматического добавления префикса. `getName()` возвращает текущее полное имя cookie.

**Путь.** `setPath()` принимает путь, в пределах которого браузер отправляет cookie. По умолчанию это `/`.

**Передача по HTTPS.** `setSecure(true)` разрешает браузеру отправлять cookie только по HTTPS.

**Значение.** `setValue()` принимает строку или `null`.

**SameSite.** `setSameSite()` принимает строку или `null` и не проверяет переданное значение. Для стандартных вариантов используйте `Cookie::SAME_SITE_NONE`, `Cookie::SAME_SITE_LAX` и `Cookie::SAME_SITE_STRICT`. Значение `null` оставляет атрибут незаданным.

Значения `Secure`, `HttpOnly` и `SameSite` можно задать через секцию `cookies` в `/bitrix/.settings.php`: ключи `secure`, `http_only` и `samesite`. Явный вызов `setSecure()`, `setHttpOnly()` или `setSameSite()` меняет значение для конкретного объекта.

## Границы

- Покрывает: методы `set*`/`get*` класса `Web\Cookie` — домен, срок, `HttpOnly`, имя, путь, `Secure`, `SameSite` — и секцию `cookies`.
- Не покрывает: создание cookie, чтение из запроса, установку cookie из AJAX-действия.
- Смежное — `@docs/framework/cookies/cookie-basics.md`, `@docs/security/csrf-samesite.md`.

## Как выбрать

- Нужна сессионная cookie — `setExpires(0)`.
- Настройка нужна для всех cookie — секция `cookies`; для одного объекта — явный `set*()`.
- Атрибут должен остаться незаданным — `setSameSite(null)`.

## Параметры

- `setDomain($domain)` / `getDomain()` — домен без порта.
- `setExpires($timestamp)` / `getExpires()` — срок действия, `0` для сессионной.
- `setHttpOnly($flag)` / `getHttpOnly()` — запрет доступа из JavaScript.
- `setPath($path)` / `getPath()` — путь отправки, по умолчанию `/`.
- `setSecure($flag)` / `getSecure()` — только HTTPS.
- `setSameSite($value)` / `getSameSite()` — `None`, `Lax`, `Strict` или `null`.

## Пример

```php
$cookie->setSameSite(Cookie::SAME_SITE_LAX);
$cookie->getSameSite();
```

```php
$cookie->setExpires(time() + 3600);
$cookie->getExpires();
```

## Антипаттерны

### ❌ Передача `SameSite` произвольной строкой
**Почему плохо:** `setSameSite()` не проверяет значение, и браузер молча проигнорирует неверный атрибут.
**Как надо:** использовать константы `Cookie::SAME_SITE_*`.

### ❌ `Secure = false` на HTTPS-сайте
**Почему плохо:** cookie может уйти по незащищенному соединению и быть перехвачена.
**Как надо:** включать `setSecure(true)` для сайтов на HTTPS, а настройку задавать в секции `cookies`.

## Чек-лист

- [ ] Для `SameSite` используются константы `Cookie::SAME_SITE_*`, а не произвольная строка?
- [ ] `setExpires()` получает Unix timestamp, а `0` оставлен для сессионной cookie?
- [ ] `Secure` включен на HTTPS-сайте?
- [ ] Значения по умолчанию заданы в секции `cookies`, а не только в коде?
- [ ] После настройки cookie добавлена в ответ через `addCookie()`?

## Связанные разделы

- @docs/framework/cookies/cookie-basics.md — установка и чтение cookie.
- @docs/framework/settings/services-and-routing.md — секция `cookies`.
- @docs/security/csrf-samesite.md — атрибут SameSite и CSRF.
