---
title: "Обработчики маршрутов"
description: "Типы обработчиков Bitrix: замыкание, метод контроллера, отдельный класс действия с RoutableAction и PublicPageController для миграции."
ai_summary: "Обработчиком маршрута может быть замыкание, метод контроллера, класс действия с RoutableAction или PublicPageController. Для контроллера своего модуля Loader::includeModule() в файле маршрутов не нужен: система подключает модуль по пространству имен."
tags: [bitrix, routing, controllers, actions, public-page-controller]
---

# Обработчики маршрутов

## Описание

В качестве обработчика маршрута можно использовать разные подходы.

**Замыкание** — анонимная функция. Подходит для простых проверок и служебных адресов: `$routes->any('/blog', static fn() => 'my blog');`.

**Контроллер** — класс, который обрабатывает запросы: `$routes->any('/blog', [BlogController::class, 'index']);`. Метод контроллера должен быть действием с суффиксом `Action`.

**Отдельное действие контроллера** — класс, который реализует конкретное действие: `$routes->any('/blog', BlogIndexAction::class);`. Класс-действия должен реализовывать интерфейс `\Bitrix\Main\Engine\Contract\RoutableAction`. Метод `getDefaultName()` возвращает имя действия из `configureActions()` контроллера, например `index`.

**Статический файл** — `PublicPageController` подключает физический файл. Используйте его только для миграции со старого движка `urlrewrite.php`. В остальных случаях применяйте контроллеры.

Для маршрута на контроллер установленного модуля отдельно вызывать `Loader::includeModule()` в файле маршрутов не нужно. При обработке запроса система вызывает `Loader::requireClass()`: он определяет модуль по пространству имен контроллера, подключает модуль и загружает класс. Например, пространство имен `My\Blog` соответствует модулю `my.blog`. Если код файла маршрутов обращается к API модуля до обработки запроса, подключите модуль через `Loader::includeModule('my.blog')` перед таким обращением.

## Границы

- Покрывает: замыкание, метод контроллера, класс действия с `RoutableAction`, `PublicPageController`, автоподключение модуля через `Loader::requireClass()`.
- Не покрывает: создание контроллера и перенос публичных страниц.
- Смежное — `@docs/framework/controllers/create-controller.md`; `@docs/framework/routing/public-pages.md`.

## Как выбрать

- Простая служебная проверка — замыкание; полноценная логика — метод контроллера.
- Действие переиспользуется в нескольких маршрутах — отдельный класс с `RoutableAction`; одно действие — метод контроллера.
- Нужен физический файл при миграции — `PublicPageController`; новая страница — контроллер.

## Параметры

- `$routes->any($uri, $handler)` — любой HTTP-метод.
- `[Controller::class, 'action']` — метод контроллера.
- `ActionClass::class` — класс действия с `RoutableAction`.
- `new \Bitrix\Main\Routing\Controllers\PublicPageController($path)` — физический файл.

## Пример

```php
$routes->any('/blog', [BlogController::class, 'index']);
```

```php
class BlogController extends \Bitrix\Main\Engine\Controller
{
    public function configureActions()
    {
        return [
            'index' => [
                'class' => BlogIndexAction::class,
                'prefilters' => [],
            ],
        ];
    }
}

class BlogIndexAction extends \Bitrix\Main\Engine\Action implements \Bitrix\Main\Engine\Contract\RoutableAction
{
    public static function getControllerClass()
    {
        return BlogController::class;
    }

    public static function getDefaultName()
    {
        return 'index';
    }

    public function run()
    {
        // ...
    }
}
```

## Антипаттерны

### ❌ `PublicPageController` для новых страниц
**Почему плохо:** это переходный инструмент для миграции: он не дает контроллера, фильтров и автоваринга.
**Как надо:** создавать маршрут на действие контроллера с `renderView()` или `renderComponent()`.

### ❌ `Loader::includeModule()` в файле маршрутов без необходимости
**Почему плохо:** лишняя загрузка модуля на каждый запрос, хотя система подключает его по пространству имен контроллера.
**Как надо:** полагаться на `Loader::requireClass()` и подключать модуль только при обращении к его API до обработки.

## Исключения и legacy

- `PublicPageController` — переходный инструмент для миграции с `urlrewrite.php`; для новых страниц применяйте контроллеры.

## Чек-лист

- [ ] Обработчик нового маршрута — метод контроллера или класс действия, а не `PublicPageController`?
- [ ] Класс действия реализует `RoutableAction` и возвращает имя из `getDefaultName()`?
- [ ] `Loader::includeModule()` в файле маршрутов вызывается только при обращении к API модуля до обработки?
- [ ] Метод контроллера-обработчика заканчивается на `Action`?

## Связанные разделы

- @docs/framework/routing/routing-setup.md — включение роутинга.
- @docs/framework/routing/public-pages.md — страницы на контроллерах.
- @docs/framework/controllers/create-controller.md — создание контроллера.
