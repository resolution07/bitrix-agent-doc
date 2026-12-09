---
title: "Подключение логгера к классу"
description: "Способы внедрения логгера: LoggerAwareInterface и LoggerAwareTrait, фабрика Logger::create и внедрение зависимости через DI."
ai_summary: "Логгер передают объекту через LoggerAwareInterface/setLogger или получают через фабрику Logger::create(). В DI-сервисах логгер внедряется через конструктор, а конкретная реализация задается в .settings.php модуля. Без конфигурации используется NullLogger."
tags: [bitrix, logger, dependency-injection, factory, psr3, d7]
---

# Подключение логгера к классу

## Описание

Логгер можно подключить к классу двумя способами: передать его извне — подходит для новых классов, или получить через встроенную фабрику — когда нельзя изменять код проекта.

Чтобы передать логгер объекту:

1. Создайте класс, который реализует интерфейс `\Psr\Log\LoggerAwareInterface`. Можно использовать трейт `\Psr\Log\LoggerAwareTrait`, он автоматически предоставляет метод `setLogger()`.
2. Создайте экземпляр класса.
3. Создайте файловый логгер с помощью `\Bitrix\Main\Diag\FileLogger`.
4. Передайте логгер в объект через метод `setLogger`.
5. Вызовите метод, который использует логирование.

Фабрика — встроенный механизм, который создает логгер по текстовому идентификатору. Она позволяет получать логгер внутри класса, а не передавать его вручную.

## Границы

- Покрывает: `LoggerAwareInterface` и `LoggerAwareTrait`, `Logger::create()`, `NullLogger`, внедрение логгера через конструктор и секцию `services` в `.settings.php`.
- Не покрывает: встроенные логгеры и уровни, форматирование сообщений.
- Смежное — `@docs/advanced/logger/overview-and-loggers.md`, `@docs/advanced/logger/settings.md`, `@docs/get-started/composer/composer-overview.md`.

## Как выбрать

- Новый класс под контролем — `LoggerAwareInterface` и `setLogger()`.
- Код проекта менять нельзя — получение логгера через `Logger::create()`.
- Сервис в DI — внедрение `LoggerInterface` через конструктор.

## Параметры

- `LoggerAwareInterface::setLogger(LoggerInterface $logger)` — установка логгера.
- `LoggerAwareTrait` — готовая реализация `setLogger()`.
- `\Bitrix\Main\Diag\Logger::create($id, $params)` — создание логгера по идентификатору.
- `NullLogger` — принимает сообщения, но ничего не записывает.

## Пример

Передача логгера объекту:

```php
use Bitrix\Main\Diag;
use Psr\Log;

class MyClass implements Log\LoggerAwareInterface
{
    use Log\LoggerAwareTrait;

    public function doSomething()
    {
        if ($this->logger)
        {
            $this->logger->error('Error!');
        }
    }
}

$object = new MyClass();
$logger = new Diag\FileLogger("/var/log/php/error.log");
$object->setLogger($logger);
$object->doSomething();
```

Получение через фабрику:

```php
use Bitrix\Main\Diag;
use Psr\Log;

class MyClass implements Log\LoggerAwareInterface
{
    use Log\LoggerAwareTrait;

    public function doSomething()
    {
        if ($logger = $this->getLogger())
        {
            $logger->error('Error!');
        }
    }

    protected function getLogger()
    {
        if ($this->logger === null)
        {
            $logger = Diag\Logger::create('myClassLogger', [$this]);
            $this->setLogger($logger);
        }
        return $this->logger;
    }
}
```

Внедрение через DI:

```php
namespace My\Testing;

use Psr\Log\LoggerInterface;
use Psr\Log\NullLogger;

final class MyService
{
    public function __construct(
        private readonly LoggerInterface $logger = new NullLogger,
    )
    {}

    public function test()
    {
        $this->logger->info('My message');
    }
}
```

Если создать экземпляр класса без дополнительной конфигурации, система будет использовать `NullLogger`, и записи не попадут никуда.

Чтобы использовать конкретный логгер, в `/local/modules/[имя-модуля]/.settings.php` добавьте обработку создания класса:

```php
return [
    'services' => [
        'value' => [
            \My\Testing\MyService::class => [
                'constructor' => static function()
                {
                    $logger = new \Bitrix\Main\Diag\FileLogger(
                        '/var/log/php/my-testing.log',
                    );

                    return new \My\Testing\MyService(
                        $logger,
                    );
                },
            ],
        ],
        'readonly' => true,
    ],
];
```

Чтобы подключить сторонний пакет, например `monolog`, настройте его аналогично:

```php
return [
    'services' => [
        'value' => [
            \My\Testing\MyService::class => [
                'constructor' => static function()
                {
                    $logger = new \Monolog\Logger('my-testing');
                    $logger->pushHandler(
                        new \Monolog\Handler\StreamHandler('/var/log/php/my-testing.log')
                    );

                    return new \My\Testing\MyService(
                        $logger,
                    );
                },
            ],
        ],
        'readonly' => true,
    ],
];
```

Предварительно настройте Composer и установите пакет через `composer require monolog/monolog`.

## Антипаттерны

### ❌ Проверка `if ($logger)` вместо `NullLogger`
```php
// ПЛОХО
if ($this->logger !== null) {
    $this->logger->info('...');
}
```
**Почему плохо:** проверки загромождают код, а message и context все равно формируются даже при отключенном логе.
**Как надо:** использовать `\Psr\Log\NullLogger`, который принимает сообщения и ничего не записывает.

## Чек-лист

- [ ] Класс реализует `LoggerAwareInterface` или получает `LoggerInterface` в конструкторе?
- [ ] Логгер не создается через `new FileLogger()` внутри бизнес-логики?
- [ ] Вместо проверок `if ($logger)` используется `NullLogger`?
- [ ] Конкретная реализация логгера задана в `.settings.php` модуля?

## Связанные разделы

- @docs/advanced/logger/overview-and-loggers.md — встроенные логгеры.
- @docs/advanced/logger/settings.md — секция `loggers` в `.settings.php`.
- @docs/get-started/composer/composer-overview.md — подключение сторонних пакетов.
