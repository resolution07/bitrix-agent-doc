---
title: "Сравнение с другими фреймворками: HTTP-слой"
description: "Контроллеры, роутинг и middleware в Bitrix Framework в сравнении с Laravel, Symfony и Yii: Engine\\Controller, файлы routes и ActionFilter."
ai_summary: "Bitrix Framework — полноценный PHP-фреймворк с модулями, роутингом и MVC-элементами. Контроллеры реализуют наследованием от Engine\\Controller или PHP-скриптами компонентов, маршруты описывают в /local/routes/*.php, а роль middleware выполняют ActionFilter."
tags: [bitrix, about, comparison, controllers, routing, middleware]
---

# Сравнение с другими фреймворками: HTTP-слой

## Описание

Bitrix Framework часто ассоциируется с 1С-Битрикс: Управление сайтом, но ядро CMS — это полноценный PHP-фреймворк. Он включает модульную структуру, роутинг, MVC-элементы, систему событий и другие компоненты, характерные для современных фреймворков. Терминология и реализация может отличаться от привычных понятий в Laravel, Symfony или Yii.

## Границы

- Покрывает: контроллеры `\Bitrix\Main\Engine\Controller` и скрипты компонентов, роутинг `/local/routes/*.php`, секцию `routing`, `/bitrix/routing_index.php`, middleware `\Bitrix\Main\Engine\ActionFilter`.
- Не покрывает: фоновые задачи, очереди и события; работу с данными и почтой.
- Смежное — `@docs/about/comparison/background-jobs.md`, `@docs/get-started/controllers/ajax-actions.md`.

## Как выбрать

- Нужны AJAX-действия и фильтры доступа — контроллер на основе `\Bitrix\Main\Engine\Controller`.
- Нужен вывод страницы с шаблоном — компонент, а не контроллер.
- Нужен собственный URL с методом — маршрут в `/local/routes/*.php`.

## Параметры

**Контроллеры.** Контроллер отвечает за обработку запроса и возврат ответа. В Bitrix Framework контроллеры реализуют двумя способами: через наследование от класса `Bitrix\Main\Engine\Controller` или через PHP-скрипты в папке `components`. Первый способ аналогичен контроллерам в Laravel и Yii, где тоже используется наследование. В Symfony маршруты привязывают к методам с помощью аннотаций `@Route`.

| Фреймворк | Реализация контроллеров |
|-----------|-------------------------|
| Bitrix | Наследование от `\Bitrix\Main\Engine\Controller` или PHP-скрипты в компонентах |
| Yii | Наследование от `yii\web\Controller` |
| Laravel | Наследование от `Illuminate\Routing\Controller` |
| Symfony | Методы класса с аннотациями `@Route` |

**Роутинг.** Определяет, какой код выполнить при обращении к URL. В Bitrix Framework маршруты описывают в файлах `/local/routes/*.php` и подключают через секцию `routing` в `/bitrix/.settings.php`. Файл `/bitrix/routing_index.php` служит точкой входа.

| Фреймворк | Реализация роутинга |
|-----------|---------------------|
| Bitrix | Файлы `/local/routes/*.php` и секция `routing` в `/bitrix/.settings.php` |
| Yii | Конфигурация в `config/web.php` через `urlManager` |
| Laravel | Файл `routes/web.php`, фасад `Route::` |
| Symfony | `config/routes.yaml` или аннотации `@Route` |

**Middleware.** Это слой между запросом и контроллером: проверяет доступ, логирует и модифицирует данные. В Bitrix Framework используются классы на основе `\Bitrix\Main\Engine\ActionFilter`, которые привязываются к методам контроллера. Это аналогично фильтрам в Yii. В Laravel middleware работают на уровне HTTP-ядра, в Symfony используют `EventSubscriber` или `KernelEvents`.

| Фреймворк | Реализация middleware |
|-----------|-----------------------|
| Bitrix | `\Bitrix\Main\Engine\ActionFilter` |
| Yii | `yii\filters\AccessControl` и другие фильтры |
| Laravel | `php artisan make:middleware` |
| Symfony | `EventSubscriber` или `KernelEvents` |

## Пример

Настройка роутинга в `/local/routes/web.php`:

```php
<?php

use Bitrix\Main\Routing\RoutingConfigurator;

return function (RoutingConfigurator $routes) {
    $routes->get('/api/orders/', function () {
        return ['status' => 'ok'];
    });
};
```

## Антипаттерны

### ❌ Смешивание контроллеров и логики компонентов в одном слое
**Почему плохо:** компоненты и `Engine\Controller` решают разные задачи: компонент отвечает за вывод, контроллер — за AJAX-действия; смешение усложняет поддержку.
**Как надо:** держать HTTP-действия в контроллерах, а представление — в шаблонах компонентов.

### ❌ Маршруты, разбросанные по файлам вне `/local/routes/`
**Почему плохо:** секция `routing` подключает только файлы из `/local/routes/`, остальные маршруты не сработают.
**Как надо:** хранить конфигурацию роутинга в `/local/routes/*.php`.

## Чек-лист

- [ ] HTTP-действия лежат в контроллере, а вывод — в шаблоне компонента?
- [ ] Маршруты описаны только в `/local/routes/*.php`?
- [ ] Секция `routing` в `/bitrix/.settings.php` подключена, если маршруты используются?
- [ ] Проверки доступа выполнены классами на основе `ActionFilter`?

## Связанные разделы

- @docs/about/comparison/background-jobs.md — задачи по расписанию, очереди и события.
- @docs/about/comparison/data-and-messaging.md — ORM, email и интеграции.
- @docs/get-started/controllers/ajax-actions.md — контроллеры в Bitrix.
