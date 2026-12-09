---
title: "HTTP-клиент: прокси, cURL, события и логи"
description: "Работа HttpClient через прокси, включение cURL, событие OnHttpClientBuildRequest и журналирование запросов по PSR-3."
ai_summary: "Прокси задается параметрами proxyHost/proxyPort, для HTTPS используется CONNECT. cURL включается опцией useCurl и ускоряет множественные запросы. Событие OnHttpClientBuildRequest позволяет изменить запрос через with*-методы, а логи настраиваются в секции loggers."
tags: [bitrix, httpclient, proxy, curl, events, logging]
---

# HTTP-клиент: прокси, cURL, события и логи

## Описание

Если запросы к внешним сервисам нужно отправлять через прокси-сервер, при создании клиента укажите хост и порт прокси. Для аутентификации добавьте логин и пароль.

Клиент поддерживает работу через HTTP и HTTPS прокси. Для схемы `http://` клиент делает запрос через прокси с указанием полного URI:

```
GET http://www.1c-bitrix.ru/ HTTP/1.1
```

Для схемы `https://` клиент использует метод `CONNECT` к прокси. После установления туннеля сокет переключается в защищенный режим:

```
CONNECT www.1c-bitrix.ru:443 HTTP/1.1
```

Прокси-серверы могут быть ограниченными, поэтому бесперебойная работа не гарантируется. Попробуйте cURL — у него более развитая поддержка прокси.

По умолчанию клиент работает через PHP-сокеты. С версии PHP 8.0 можно подключить библиотеку cURL. Она работает быстрее, особенно при множественных или асинхронных запросах.

## Границы

- Покрывает: прокси (`proxyHost`, `proxyPort`, `proxyUser`, `proxyPassword`, CONNECT для HTTPS), cURL (`useCurl`, `curlLogFile`), событие `OnHttpClientBuildRequest`, PSR-3 логи в секции `loggers`.
- Не покрывает: общие параметры клиента и таймауты, методы legacy и PSR-18.
- Смежное — `@docs/advanced/http-client/configuration.md`, `@docs/advanced/logger/overview-and-loggers.md`.

## Как выбрать

- Нужны множественные или асинхронные запросы — включить `useCurl`.
- Прокси-сервер нестабилен через сокеты — перейти на cURL с его поддержкой прокси.

## Параметры

- `proxyHost`, `proxyPort`, `proxyUser`, `proxyPassword` — параметры прокси.
- `useCurl => true` — включить cURL.
- `curlLogFile` — путь к файлу отладочных сообщений cURL.
- `sendEvents` — включает событие `OnHttpClientBuildRequest` (по умолчанию `true`).
- `loggers` — секция `.settings.php` для PSR-3 логов.

## Пример

Прокси:

```php
$http = new HttpClient([
    'proxyHost' => '185.135.157.89',
    'proxyPort' => '8080',
]);
```

cURL:

```php
$http = new HttpClient([
    'useCurl' => true,
    'curlLogFile' => '/home/bitrix/www/curl.log',
]);
```

Событие `OnHttpClientBuildRequest` доступно с версии 23.800.0 главного модуля. Оно срабатывает перед каждым запросом — после создания объекта запроса, но до его отправки. Объекты PSR-7 неизменяемые, поэтому изменения выполняются через методы `with*`.

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'main',
    'OnHttpClientBuildRequest',
    'MyOnHttpClientBuildRequest'
);

function MyOnHttpClientBuildRequest(\Bitrix\Main\Web\Http\RequestEvent $event)
{
    $client = $event->getClient();
    $client->setProxy('');

    $request = $event->getRequest();
    $request = $request->withHeader('MyHeader', 'MyValue');

    $result = new \Bitrix\Main\Web\Http\RequestEventResult($request);
    $event->addResult($result);
}
```

Логи настраиваются в файле `.settings.php`. Запись каждого запроса в отдельный файл:

```php
return [
    'loggers' => [
        'value' => [
            'main.HttpClient' => [
                'constructor' => function (\Bitrix\Main\Web\Http\DebugInterface $debug, \Psr\Http\Message\RequestInterface $request) {
                    $debug->setDebugLevel(\Bitrix\Main\Web\HttpDebug::ALL);
                    return new \Bitrix\Main\Diag\FileLogger('/home/bitrix/www/httplog'. spl_object_hash($request) . '.log');
                },
                'level' => \Psr\Log\LogLevel::DEBUG,
            ],
        ],
    ],
];
```

Запись только URL внешних обращений выполняется кастомным форматтером:

```php
return [
    'loggers' => [
        'value' => [
            'main.HttpClient' => [
                'constructor' => function (\Bitrix\Main\Web\Http\DebugInterface $debug, \Psr\Http\Message\RequestInterface $request) {
                    $debug->setDebugLevel(\Bitrix\Main\Web\HttpDebug::REQUEST_HEADERS);

                    $logger = new \Bitrix\Main\Diag\FileLogger($_SERVER['DOCUMENT_ROOT'] . '/http.log');

                    $logger->setFormatter(
                        new class($request) implements \Bitrix\Main\Diag\LogFormatterInterface
                        {
                            public function __construct(public \Psr\Http\Message\RequestInterface $request) {}

                            public function format($message, array $context = []): string
                            {
                                // Игнорировать запросы push-сервера
                                if ($this->request->getUri()->getPort() === 1337)
                                {
                                    return '';
                                }

                                return $this->request->getUri() . " \t" . $_SERVER['REQUEST_URI'] . "\n";
                            }
                        }
                    );

                    return $logger;
                },
                'level' => \Psr\Log\LogLevel::DEBUG,
            ],
        ],
        'readonly' => true,
    ],
];
```

## Антипаттерны

### ❌ Отключение проверки SSL без необходимости
```php
// ПЛОХО
$http = new HttpClient(['disableSslVerification' => true]);
```
**Почему плохо:** отключается проверка сертификата, и запрос уязвим к подмене сервера (MITM).
**Как надо:** оставлять проверку включенной; отключать только для локальной отладки на изолированном стенде.

## Чек-лист

- [ ] Проверка SSL не отключена через `disableSslVerification` без необходимости?
- [ ] Для HTTPS-прокси заданы хост, порт и учетные данные?
- [ ] cURL включен там, где важна скорость множественных запросов?
- [ ] Изменения запроса в `OnHttpClientBuildRequest` выполнены через `with*`-методы?
- [ ] Логи клиента настроены в секции `loggers` и пишутся вне `DOCUMENT_ROOT`?

## Связанные разделы

- @docs/advanced/http-client/configuration.md — параметры клиента.
- @docs/advanced/logger/overview-and-loggers.md — настройка логгеров.
