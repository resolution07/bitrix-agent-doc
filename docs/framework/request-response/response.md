---
title: "Объект ответа Response"
description: "Класс Bitrix\\Main\\HttpResponse: заголовки, cookie и содержимое ответа, получение объекта из контекста и отправка через Application::end()."
ai_summary: "HttpResponse хранит заголовки, cookies и контент. Объект текущего ответа получают через Context::getCurrent()->getResponse(). addHeader(), setHeaders(), addCookie(), setContent() настраивают ответ. Отправляет его Application::end(0, $response)."
tags: [bitrix, d7, response, httpresponse, headers, cookies]
---

# Объект ответа Response

## Описание

Класс `\Bitrix\Main\HttpResponse` хранит заголовки, cookies и содержимое HTTP-ответа. Методы класса вызывайте через объект ответа из текущего контекста.

Для изменения ответа текущей страницы используйте `Context::getCurrent()->getResponse()`. Объект, созданный через `new HttpResponse()`, ядро само не отправит: его нужно явно передать приложению или отправить методом `send()`.

**HTTP-заголовки** представлены классом `\Bitrix\Main\Web\HttpHeaders`. Метод `addHeader($name, $value)` добавляет заголовок. Чтобы заменить весь набор, создайте `HttpHeaders`, добавьте нужные значения через `add()` и передайте объект в `setHeaders()`. Метод `getHeaders()` возвращает текущие заголовки.

**Cookies** добавляются объектом `\Bitrix\Main\Web\Cookie` через `addCookie($cookie)`. Метод `getCookies()` возвращает установленные cookie. Помните, что сервер прочитает их только в следующем запросе.

**Содержимое ответа** задается методом `setContent($content)` и читается через `getContent()`.

Метод `Application::end(0, $response)` отправляет подготовленный ответ и завершает приложение. Это удобно для обработчиков, которые формируют ответ полностью самостоятельно.

## Границы

- Покрывает: `Bitrix\Main\HttpResponse` — `addHeader()`, `setHeaders()`, `addCookie()`, `setContent()`, отправку через `Application::end()`.
- Не покрывает: объект запроса и готовые форматы ответов.
- Смежное — `@docs/framework/request-response/request.md`, `@docs/framework/request-response/response-formats.md`.

## Как выбрать

- Нужно изменить ответ текущей страницы — `Context::getCurrent()->getResponse()`.
- Ответ формируется полностью вручную — создайте объект и передайте в `Application::end(0, $response)`.
- Нужен готовый JSON или файл — см. `@docs/framework/request-response/response-formats.md`.

## Параметры

- `addHeader($name, $value)` — добавить заголовок.
- `setHeaders(HttpHeaders $headers)` — заменить набор заголовков.
- `getHeaders()` — получить заголовки.
- `addCookie(Cookie $cookie)` / `getCookies()` — работа с cookie.
- `setContent($content)` / `getContent()` — содержимое ответа.

## Пример

```php
use Bitrix\Main\Application;
use Bitrix\Main\Context;
use Bitrix\Main\Web\Cookie;

$response = Context::getCurrent()->getResponse();
$response->addHeader('Content-Type', 'text/plain; charset=UTF-8'); // добавить заголовок
$response->addCookie(new Cookie('display_mode', 'compact')); // добавить cookie
$response->setContent('Hello, world!'); // установить контент

Application::getInstance()->end(0, $response);
```

## Антипаттерны

### ❌ Создание `new HttpResponse()` без отправки
**Почему плохо:** ядро не отправляет созданный вручную объект, поэтому клиент не получит ни заголовков, ни содержимого.
**Как надо:** работать с ответом из контекста или явно передать объект в `Application::end()`.

### ❌ Установка заголовков после вывода контента
**Почему плохо:** после начала вывода заголовки уже отправлены, и изменение не применится.
**Как надо:** настраивать заголовки до вывода и до вызова `Application::end()`.

## Чек-лист

- [ ] Ответ получен из контекста или явно передан в `Application::end()`?
- [ ] Заголовки установлены до вывода контента?
- [ ] Cookie добавлены через `addCookie()` и читаются только в следующем запросе?
- [ ] `setHeaders()` получает объект `HttpHeaders`, а не массив?
- [ ] `send()` вызван, если объект создан через `new HttpResponse()`?

## Связанные разделы

- @docs/framework/request-response/request.md — объект запроса.
- @docs/framework/request-response/response-formats.md — готовые форматы ответов.
- @docs/framework/cookies/cookie-basics.md — параметры cookie.
