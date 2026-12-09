---
title: "Объект запроса Request"
description: "Класс Bitrix\\Main\\Request и его наследник HttpRequest: параметры GET, POST, файлы и cookie, данные о методе и запрошенной странице, экранирование вывода."
ai_summary: "Request предоставляет информацию о текущем запросе и расширяет ParameterDictionary. get() объединяет GET и POST, getQuery(), getPost(), getFile(), getCookie() дают отдельные источники. getRequestMethod(), isPost(), isAjaxRequest(), isHttps() описывают запрос. Данные требуют экранирования."
tags: [bitrix, d7, request, httprequest, get, post, cookies]
---

# Объект запроса Request

## Описание

Request — это абстрактный класс, который предоставляет информацию о текущем запросе. Он позволяет узнать метод и протокол, запрошенный URL, переданные параметры и другие данные. Класс расширяет `\Bitrix\Main\Type\ParameterDictionary` и обращается к пространствам имен `\Main\Type`, `\Main\IO` и `\Main\Text`.

Метод `get()` возвращает параметр из объединенных GET- и POST-данных. При совпадении имен используется значение из POST. Параметры запроса доступны только для чтения: вызов `set('param', $value)` бросает исключение `\Bitrix\Main\NotSupportedException`.

Для отдельных источников используйте `getQuery()` и `getQueryList()` для GET, `getPost()` и `getPostList()` для POST, `getFile()` и `getFileList()` для загруженных файлов, `getCookie()` и `getCookieList()` для cookie.

Данные о запросе: `getRequestMethod()` возвращает метод, `isPost()`, `isAjaxRequest()` и `isHttps()` проверяют тип запроса. `isAdminSection()` показывает, что запрос идет в административный раздел, `getRequestUri()` возвращает запрошенный адрес, `getRequestedPage()` — страницу, `getRequestedPageDirectory()` — директорию.

Класс `HttpRequest` — наследник `Request` для HTTP-запросов. Он предоставляет доступ к методу запроса, URL и переданным параметрам вместо глобальных переменных `$_GET` и `$_POST`. Создавать объект вручную не требуется: его получают через приложение и контекст.

## Границы

- Покрывает: `Bitrix\Main\Request` и `HttpRequest` — `get()`, `getQuery()`, `getPost()`, `getFile()`, `getCookie()`, `getRequestMethod()`, `isAjaxRequest()`, экранирование.
- Не покрывает: объект ответа и установку cookie.
- Смежное — `@docs/framework/request-response/response.md`, `@docs/framework/cookies/cookie-basics.md`.

## Как выбрать

- Нужен параметр из GET или POST — `get()`; из конкретного источника — `getQuery()` или `getPost()`.
- Нужно узнать тип запроса — `isPost()`, `isAjaxRequest()` или `isHttps()`.
- Нужен адрес страницы — `getRequestUri()` или `getRequestedPage()`.

## Параметры

- `get($name)` — параметр из объединенных GET и POST.
- `getQuery($name)` / `getPost($name)` / `getFile($name)` / `getCookie($name)` — отдельные источники.
- `getRequestMethod()`, `isPost()`, `isAjaxRequest()`, `isHttps()` — характеристики запроса.
- `getRequestUri()`, `getRequestedPage()`, `getRequestedPageDirectory()` — данные о странице.

## Пример

```php
use Bitrix\Main\Application;

$request = Application::getInstance()->getContext()->getRequest();
$name = $request->getPost('name');
$email = $request->getQuery('email');
```

```php
if (is_string($email))
{
    echo htmlspecialcharsbx($email);
}
```

## Антипаттерны

### ❌ Использование `$_GET` и `$_POST` напрямую
**Почему плохо:** обходит объект запроса, не поддерживает подмену и тестирование, а также смешивает источники данных.
**Как надо:** получать значения через `getQuery()`, `getPost()` или `get()`.

### ❌ Вывод значения запроса без экранирования
**Почему плохо:** `getQuery()` может вернуть строку, массив или `null`; прямой вывод в HTML создает XSS и ошибки типов.
**Как надо:** проверять `is_string()` и применять `htmlspecialcharsbx()` или `HtmlFilter::encode()`.

## Чек-лист

- [ ] Значения читаются через `getQuery()` или `getPost()`, а не из `$_GET` и `$_POST`?
- [ ] Перед выводом проверяется `is_string()` и применяется `htmlspecialcharsbx()`?
- [ ] Метод `set()` не используется, так как бросает `NotSupportedException`?
- [ ] Для загруженных файлов используется `getFile()`, а не `$_FILES`?
- [ ] Тип запроса проверяется через `isPost()` или `getRequestMethod()`?

## Связанные разделы

- @docs/framework/request-response/response.md — объект ответа.
- @docs/framework/app-and-context.md — контекст и получение запроса.
- @docs/framework/cookies/cookie-basics.md — чтение cookie.
