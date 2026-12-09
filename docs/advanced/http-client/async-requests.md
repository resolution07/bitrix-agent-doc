---
title: "Асинхронные HTTP-запросы"
description: "Метод sendAsyncRequest и объект Promise: wait() без контроля порядка, сохранение порядка запросов и обработка через then()."
ai_summary: "sendAsyncRequest() добавляет запрос в очередь и возвращает Promise. wait() выполняет очередь и отдает ответы по мере готовности, а wait() на конкретном Promise сохраняет соответствие URL и результата. then() обрабатывает ответы callback-функциями."
tags: [bitrix, httpclient, async, promise, http, d7]
---

# Асинхронные HTTP-запросы

## Описание

Обычные HTTP-запросы выполняются синхронно и последовательно: клиент отправляет первый запрос, ждет ответ, затем отправляет следующий. Общее время складывается из всех задержек.

Асинхронные запросы отправляются и после этого не блокируют поток выполнения ожиданием ответа. Клиент не ждет ответ от первого сервера, а сразу отправляет следующий запрос. Это сокращает общее время выполнения, особенно при работе с медленными внешними сервисами.

Для асинхронных запросов используйте метод `sendAsyncRequest()`. Он добавляет запрос в очередь и возвращает объект `Promise` — контейнер для отложенного результата. `Promise` — внутренний инструмент Bitrix Framework, не связанный со стандартами PSR; он поддерживает интерфейс `\Http\Promise\Promise`.

## Границы

- Покрывает: `sendAsyncRequest()`, объект `Promise` — `wait()`, `then()`, `getRequest()`, порядок ответов и выполнение очереди в фоне.
- Не покрывает: синхронные запросы PSR-18 и legacy-методы, прокси и события клиента.
- Смежное — `@docs/advanced/http-client/psr18-mode.md`, `@docs/advanced/http-client/transport-and-events.md`.

## Как выбрать

- Нужно соответствие ответа и URL — `wait()` на каждом `Promise`.
- Порядок не важен — общий `$http->wait()` по всей очереди.
- Результаты не нужны на странице — не вызывать `wait()`, очередь выполнится в фоне.

## Параметры

- `sendAsyncRequest(RequestInterface $request): Promise` — поставить запрос в очередь.
- `wait()` — выполнить все запросы и вернуть ответы в порядке получения.
- `Promise::wait()` — вернуть ответ конкретного запроса.
- `Promise::then($onFulfilled, $onRejected = null)` — обработка ответа или ошибки.
- `Promise::getRequest()` — исходный запрос.

## Пример

Ответы без контроля порядка:

```php
use Bitrix\Main\Web\HttpClient;
use Bitrix\Main\Web\Uri;
use Bitrix\Main\Web\Http\Request;
use Bitrix\Main\Web\Http\Method;
use Bitrix\Main\Web\Http\ClientException;

$http = new HttpClient();

$urls = [
    'http://www.example.ru/images/t/top1.jpg',
    'http://1с-битрикс.рф',
    'https://www.1c-bitrix.ru/',
];

foreach ($urls as $url)
{
    $request = new Request(Method::GET, new Uri($url));
    $http->sendAsyncRequest($request);
}

try
{
    foreach ($http->wait() as $response)
    {
        var_dump($response->getStatusCode());
    }
}
catch (ClientException $e)
{
    var_dump($e->getMessage());
}
```

Сохранение порядка запросов:

```php
$promises = [];

foreach ($urls as $url)
{
    $request = new Request(Method::GET, new Uri($url));
    $promises[] = $http->sendAsyncRequest($request);
}

foreach ($promises as $promise)
{
    try
    {
        $response = $promise->wait();
        var_dump($promise->getRequest()->getUri()->getHost());
        var_dump($response->getStatusCode());
    }
    catch (ClientException $e)
    {
        var_dump($e->getMessage());
    }
}
```

Обработка через callback-функции:

```php
foreach ($urls as $url)
{
    $request = new Request(Method::GET, new Uri($url));
    $promise = $http->sendAsyncRequest($request);

    $promise->then(function ($response) use ($promise) {
        var_dump($promise->getRequest()->getUri()->getHost());
        var_dump($response->getStatusCode());
        return $response;
    });
}

$http->wait();
```

Метод `then()` принимает первую callback-функцию для успешного ответа и вторую для ошибки. Вторую можно не указывать, если обработка ошибок не требуется.

Если не вызвать `$http->wait()` явно, очередь запросов выполнится в фоновом задании ядра. Это ускоряет отдачу страницы пользователю. Используйте такой подход, когда результаты не нужно показывать — например, при отправке уведомлений. В этом случае замените `var_dump()` на `AddMessage2Log()`.

## Чек-лист

- [ ] Для сохранения соответствия URL и ответа вызывается `wait()` на конкретном `Promise`?
- [ ] Ошибки запросов обрабатываются через `then()` или перехват `ClientException`?
- [ ] Если `wait()` не вызывается, результаты действительно не нужны на странице?
- [ ] `Promise` используется как инструмент Bitrix Framework, без расчета на PSR-стандарт?

## Связанные разделы

- @docs/advanced/http-client/psr18-mode.md — синхронные запросы PSR-18.
- @docs/advanced/http-client/transport-and-events.md — прокси, cURL и события.
