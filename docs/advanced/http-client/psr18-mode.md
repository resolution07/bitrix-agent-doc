---
title: "HTTP-клиент: режим PSR-18"
description: "Отправка запросов через sendRequest: PSR-7 объекты Request, Response, Stream, POST формы и файла, ручная обработка редиректов."
ai_summary: "PSR-18 определяет единый метод sendRequest(RequestInterface): ResponseInterface. В ядре есть Uri, Request, Response, Stream и классы исключений. Клиент не следует редиректам автоматически и возвращает ответ с заголовком Location."
tags: [bitrix, httpclient, psr18, psr7, http, d7]
---

# HTTP-клиент: режим PSR-18

## Описание

PSR-18 — это стандарт PHP-FIG для HTTP-клиентов. Он определяет единый способ отправки запросов и обработки ответов.

Интерфейс `\Psr\Http\Client\ClientInterface` содержит один метод для отправки HTTP-запроса:

```php
interface ClientInterface
{
    public function sendRequest(RequestInterface $request): ResponseInterface;
}
```

Чтобы отправить запрос, создайте объект запроса `RequestInterface` и передайте его в метод `sendRequest()`. Клиент вернет объект ответа `ResponseInterface`.

В ядре реализованы все необходимые компоненты PSR-7 и PSR-18:

- `\Bitrix\Main\Web\Uri` — унифицированный идентификатор ресурса.
- `\Bitrix\Main\Web\Http\Request` — запрос.
- `\Bitrix\Main\Web\Http\Response` — ответ.
- `\Bitrix\Main\Web\Http\Stream` — тело запроса или ответа.
- `\Bitrix\Main\Web\Http\ClientException` — общее исключение клиента.
- `\Bitrix\Main\Web\Http\RequestException` — ошибка при обработке запроса.
- `\Bitrix\Main\Web\Http\NetworkException` — сетевая ошибка, например таймаут или недоступность хоста.

## Границы

- Покрывает: PSR-18 `sendRequest()`, объекты PSR-7 `Uri`, `Request`, `Response`, `Stream`, `MultipartStream`, исключения клиента и ручную обработку редиректов.
- Не покрывает: упрощенные методы `get()`, `post()`, `download()`, асинхронные запросы.
- Смежное — `@docs/advanced/http-client/async-requests.md`, `@docs/advanced/http-client/legacy-mode.md`.

## Параметры

- `Method::GET`, `Method::POST` — HTTP-метод запроса.
- `new Request($method, $uri, $headers, $body)` — объект запроса.
- `sendRequest(RequestInterface $request)` — отправка.
- `getStatusCode()`, `getHeaders()`, `getBody()` — данные ответа.
- `withUri()`, `withHeader()` — неизменяемые модификаторы запроса.

## Пример

POST с данными формы:

```php
use Bitrix\Main\Web\HttpClient;
use Bitrix\Main\Web\Uri;
use Bitrix\Main\Web\Http\Request;
use Bitrix\Main\Web\Http\Method;
use Bitrix\Main\Web\Http\Stream;
use Bitrix\Main\Web\Http\ClientException;

$http = new HttpClient([
    'compress' => true,
]);

$data = [
    'k1' => 'v1',
    'k2' => 'v2',
];

$uri = new Uri('http://demo.local/test.php');

$body = new Stream('php://temp', 'r+');
$body->write(http_build_query($data, '', '&'));

$request = new Request(Method::POST, $uri, [], $body);

try
{
    $response = $http->sendRequest($request);

    var_dump($response->getStatusCode());
    var_dump($response->getHeaders());
    var_dump((string)$response->getBody());
}
catch (ClientException $e)
{
    var_dump($e->getMessage());
}
```

POST с файлом:

```php
use Bitrix\Main\Web\HttpClient;
use Bitrix\Main\Web\Uri;
use Bitrix\Main\Web\Http\Request;
use Bitrix\Main\Web\Http\Method;
use Bitrix\Main\Web\Http\MultipartStream;
use Bitrix\Main\Web\Http\ClientException;

$http = new HttpClient([
    'compress' => true,
]);

// Открываем файл для чтения
$res = fopen('/home/bitrix/www/photo.jpg', 'r');

$data = [
    'k1' => 'v1',
    'k2' => 'v2',
    'k3' => [
        'resource' => $res,      // ссылка на открытый файл
        'filename' => 'pic.jpg', // имя файла, которое увидит сервер
    ],
];

$uri = new Uri('http://demo.local/test.php');

// MultipartStream автоматически сформирует тело запроса
$body = new MultipartStream($data);

// Указываем Content-Type с boundary, который сгенерировал MultipartStream
$headers = [
    'User-Agent' => 'bitrix',
    'Content-type' => 'multipart/form-data; boundary=' . $body->getBoundary(),
];

$request = new Request(Method::POST, $uri, $headers, $body);

// Закрываем файл после использования
fclose($res);

try
{
    $response = $http->sendRequest($request);

    var_dump($response->getStatusCode());
    var_dump($response->getHeaders());
    var_dump((string)$response->getBody());
}
catch (ClientException $e)
{
    var_dump($e->getMessage());
}
```

Ручная обработка редиректов:

```php
use Bitrix\Main\Web\HttpClient;
use Bitrix\Main\Web\Uri;
use Bitrix\Main\Web\Http\Request;
use Bitrix\Main\Web\Http\Method;
use Bitrix\Main\Web\Http\ClientException;

$http = new HttpClient([
    'compress' => true,
    'disableSslVerification' => true,
]);

$uri = new Uri('http://1с-битрикс.рф/');
$request = new Request(Method::GET, $uri);

try
{
    do
    {
        $response = $http->sendRequest($request);

        if ($response->hasHeader('Location'))
        {
            $location = $response->getHeader('Location')[0];
            $request = $request->withUri(new Uri($location));
        }
    }
    while ($response->hasHeader('Location'));
}
catch (ClientException $e)
{
    var_dump($e->getMessage());
}
```

В режиме PSR-18 клиент не переходит по новому адресу. Он возвращает исходный ответ с кодом и заголовком `Location`. Клиент автоматически преобразует кириллические домены в Punycode.

## Чек-лист

- [ ] Запрос собран объектами PSR-7 и отправлен через `sendRequest()`?
- [ ] Исключения `ClientException`, `RequestException`, `NetworkException` обрабатываются?
- [ ] Редиректы обрабатываются вручную по заголовку `Location`?
- [ ] Файл закрывается после формирования `MultipartStream`?
- [ ] `Content-Type` с boundary берется из `$body->getBoundary()`?

## Связанные разделы

- @docs/advanced/http-client/async-requests.md — асинхронные запросы.
- @docs/advanced/http-client/legacy-mode.md — упрощенные методы.
