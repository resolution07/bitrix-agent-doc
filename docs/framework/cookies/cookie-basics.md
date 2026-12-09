---
title: "Установка и чтение cookie"
description: "Класс Bitrix\\Main\\Web\\Cookie: создание cookie, добавление в ответ, чтение через HttpRequest, значения по умолчанию и префикс BITRIX_SM_."
ai_summary: "Cookie создается объектом Web\\Cookie и добавляется в ответ через HttpResponse::addCookie(). Сервер прочитает его только в следующем запросе через getCookie(). По умолчанию имя получает префикс BITRIX_SM_, срок — 360 дней, HttpOnly включен."
tags: [bitrix, cookies, http, response, request]
---

# Установка и чтение cookie

## Описание

Для работы с cookie предназначен класс `Bitrix\Main\Web\Cookie`: он задает имя, значение, срок действия и путь.

Чтобы установить cookie, используйте класс `Bitrix\Main\HttpResponse`. Создайте объект cookie, настройте домен, путь и флаги безопасности, затем добавьте cookie в ответ текущего контекста.

Когда вы добавляете cookie в ответ, они отправляются клиенту и сохраняются у него. Однако сервер сможет прочитать эти файлы cookie только при следующем запросе клиента, так как текущий запрос их еще не получил.

Если параметры не заданы явно, `Web\Cookie` использует значения по умолчанию: срок действия — текущее время плюс 360 дней (для сессионной cookie передайте `0`), путь — `/`, домен — подходящий домен из настроек сайтов, `HttpOnly` — `true`, `Secure` — `false`, `SameSite` — не задан.

По умолчанию `Web\Cookie` добавляет к имени префикс `BITRIX_SM_`: cookie с именем `example_cookie` сохраняется в браузере как `BITRIX_SM_example_cookie`. Значение `BITRIX_SM` задается опцией главного модуля `cookie_name` и может отличаться на конкретном сайте. Четвертый аргумент конструктора `$addPrefix = false` отключает добавление префикса.

`HttpRequest::getCookie('example_cookie')` получает только cookie с префиксом и принимает имя без него. Чтобы получить cookie без префикса или прочитать исходное значение по полному имени, используйте `getCookieRaw()`. В отличие от `getCookie()`, этот метод не расшифровывает защищенные cookie.

## Границы

- Покрывает: `Bitrix\Main\Web\Cookie`, `HttpResponse::addCookie()`, чтение через `getCookie()` и `getCookieRaw()`, префикс `BITRIX_SM_`, значения по умолчанию.
- Не покрывает: отдельные методы `set*`/`get*` параметров cookie и установку cookie из AJAX.
- Смежное — `@docs/framework/cookies/cookie-parameters.md`, `@docs/framework/cookies/cookie-ajax.md`.

## Как выбрать

- Нужна сессионная cookie — передайте срок `0`.
- Нужно имя без префикса — `$addPrefix = false` и чтение через `getCookieRaw()`.
- Нужно прочитать cookie — `getCookie()` для префиксных, `getCookieRaw()` для остальных.

## Параметры

- `new Cookie($name, $value, $expires, $addPrefix = true)` — объект cookie.
- `$response->addCookie($cookie)` — добавить cookie в ответ.
- `$request->getCookie($name)` — прочитать cookie с префиксом.
- `$request->getCookieRaw($name)` — прочитать cookie без префикса или по полному имени.

## Пример

```php
use Bitrix\Main\Context;
use Bitrix\Main\Web\Cookie;

$cookie = new Cookie('example_cookie', 'cookie_value', time() + 3600); // действует 1 час

$cookie->setDomain('example.com');
$cookie->setPath('/');
$cookie->setSecure(false); // true, если нужно передавать только по HTTPS
$cookie->setHttpOnly(true); // запретить доступ к cookie из JavaScript

$response = Context::getCurrent()->getResponse();
$response->addCookie($cookie);
```

## Антипаттерны

### ❌ Чтение только что установленной cookie в том же запросе
**Почему плохо:** cookie уходит клиенту с ответом и появляется в `$_COOKIE` только в следующем запросе, поэтому чтение вернет `null`.
**Как надо:** передавать значение в текущем запросе через переменную или сохранять его в сессии.

### ❌ Использование `setName()` для cookie, которую потом читают через `getCookie()`
**Почему плохо:** `setName()` заменяет имя без добавления префикса, и `getCookie('session_id')` не найдет такую cookie.
**Как надо:** читать её через `getCookieRaw()` или не менять имя вручную.

## Чек-лист

- [ ] Cookie добавлена в ответ через `addCookie()`?
- [ ] Значение читается в следующем запросе, а не в том же?
- [ ] Имя при чтении через `getCookie()` передается без префикса `BITRIX_SM_`?
- [ ] Для cookie без префикса используется `getCookieRaw()`?
- [ ] `Secure` включен, если сайт работает по HTTPS?

## Связанные разделы

- @docs/framework/cookies/cookie-parameters.md — все параметры cookie.
- @docs/framework/cookies/cookie-ajax.md — установка cookie из AJAX.
- @docs/framework/request-response/response.md — работа с ответом.
