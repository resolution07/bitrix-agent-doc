---
title: "HTTP-клиент: legacy-режим"
description: "Готовые методы HttpClient: GET, скачивание файла, POST формы и JSON, работа с cookies и условное чтение тела через shouldFetchBody."
ai_summary: "Legacy-режим HttpClient дает методы get(), post(), download() и query() без ручной сборки запроса. Клиент сам добавляет заголовки, выполняет редиректы и распаковывает ответ. shouldFetchBody() позволяет решать, читать ли тело ответа, после получения заголовков."
tags: [bitrix, httpclient, legacy, http, cookies, d7]
---

# HTTP-клиент: legacy-режим

## Описание

Legacy-режим использует готовые методы: `get()`, `post()`, `download()` и другие. Эти методы упрощают работу с HTTP — не нужно вручную собирать запрос и обрабатывать потоки. Достаточно вызвать один метод с нужными параметрами.

Клиент автоматически добавляет недостающие заголовки: `Host`, `Connection: close`, `Accept: */*`, `Accept-Language: en` и другие. Явно указывать их необязательно.

## Границы

- Покрывает: legacy-методы `HttpClient` — `get()`, `post()`, `download()`, `query()`, `getStatus()`, `getHeaders()`, `getError()`, `setHeader()`, cookies, `shouldFetchBody()`.
- Не покрывает: параметры клиента в `.settings.php`, запросы PSR-18.
- Смежное — `@docs/advanced/http-client/configuration.md`, `@docs/advanced/http-client/psr18-mode.md`.

## Как выбрать

- Тело нужно читать всегда — достаточно параметра `waitResponse`.
- Решение зависит от заголовков ответа — `shouldFetchBody()`.

## Параметры

- `get($url)` — GET-запрос, возвращает тело ответа или `false`.
- `post($url, $data)` — POST-запрос; массив преобразуется в строку `ключ=значение` с `Content-Type: application/x-www-form-urlencoded`.
- `download($url, $path)` — скачивание файла, по умолчанию методом GET.
- `query($method, $url)` — произвольный HTTP-метод.
- `getStatus()`, `getHeaders()`, `getError()` — статус, заголовки и ошибка последнего запроса.
- `setHeader($name, $value)` — ручная установка заголовка.
- `getCookies()`, `setCookies($cookies)` — работа с cookies.
- `shouldFetchBody(callable $callback)` — решение о чтении тела после заголовков.

## Пример

GET-запрос:

```php
use Bitrix\Main\Web\HttpClient;

$http = new HttpClient([
    'compress' => true,
    'headers' => [
        'User-Agent' => 'bitrix',
    ],
]);

$result = $http->get('https://1c-bitrix.ru/');

if ($result !== false)
{
    var_dump($http->getStatus());
    var_dump($http->getHeaders());
}
else
{
    var_dump($http->getError());
}
```

Скачивание файла:

```php
use Bitrix\Main\Web\HttpClient;

$httpClient = new HttpClient();
$httpClient->download(
    'http://www.example.ru/robots.txt',
    $_SERVER['DOCUMENT_ROOT'].'/upload/my.txt'
);
```

Отправка формы и JSON:

```php
use Bitrix\Main\Web\HttpClient;

$httpClient = new HttpClient();
$response = $httpClient->post('http://www.example.ru/form', ['x' => 1, 'y' => 2]);
```

```php
use Bitrix\Main\Web\HttpClient;

$httpClient = new HttpClient();
$httpClient->setHeader('Content-Type', 'application/json');
$response = $httpClient->post(
    'http://www.example.ru',
    json_encode(['x' => 1])
);
```

Авторизация по cookies:

```php
use Bitrix\Main\Web\HttpClient;

$url = "http://www.example.ru";
$url2 = "http://www.example.ru/form_request";
$post = "val1=true&val2=false";

$httpClient = new HttpClient();
$httpClient->query('GET', $url);
$cookie = $httpClient->getCookies()->toArray();

$httpClient->setHeader('Content-Type', 'application/x-www-form-urlencoded');
$httpClient->setCookies($cookie);
$response = $httpClient->post($url2, $post);
```

Условное чтение тела:

```php
use Bitrix\Main\Web\HttpClient;
use Bitrix\Main\Web\Http\Response;
use Psr\Http\Message\RequestInterface;

$http = new HttpClient();

$http->shouldFetchBody(function (Response $response) {
    return ($response->getHeadersCollection()->getContentType() === 'text/html');
});

$result = $http->get('https://www.1c-bitrix.ru/');
var_dump($result);
```

С версии 23.300.0 главного модуля `shouldFetchBody()` позволяет динамически управлять чтением тела вместо параметра `waitResponse`. Callback получает объект ответа с заголовками и исходный запрос; `true` — прочитать тело, `false` — прервать соединение после заголовков.

## Чек-лист

- [ ] Для GET, формы или скачивания используется готовый метод, а не ручная сборка запроса?
- [ ] Результат проверяется на `false`, а ошибка читается через `getError()`?
- [ ] Cookies передаются через `setCookies()`/`getCookies()`, а не вручную в заголовке?
- [ ] Динамическое чтение тела реализовано через `shouldFetchBody()`, а не только `waitResponse`?

## Связанные разделы

- @docs/advanced/http-client/configuration.md — параметры клиента.
- @docs/advanced/http-client/psr18-mode.md — полный контроль над запросом.
