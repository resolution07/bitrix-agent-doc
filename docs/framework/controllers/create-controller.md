---
title: "Создание контроллера и HTTP-маршрут"
description: "Генерация контроллера командой make:controller, действие с атрибутами доступа, регистрация маршрута в /local/routes/web.php и проверка через curl."
ai_summary: "make:controller создает класс контроллера с действиями. Действие настраивается атрибутами Authentication и HttpMethod. HTTP-маршрут регистрируется в /local/routes/web.php, секция routing подключает файл. Проверка выполняется через curl с Basic Authentication."
tags: [bitrix, controllers, make-controller, routing, http, json]
---

# Создание контроллера и HTTP-маршрут

## Описание

Команда `make:controller` создает класс контроллера и заданные действия. Параметры команды: `<controller-name>` — имя контроллера, `-m <module-id>` — идентификатор модуля, `--actions=<action-names>` — имена действий через запятую, `-C <context>` — контекст контроллера, `--no-interaction` — отключение дополнительных запросов.

Без параметра контекста команда создает контроллер в корневом пространстве имен модуля. В примерах используются контексты `Web` и `Ajax`, чтобы разделить HTTP- и AJAX-действия.

Метод `init()` из сгенерированного шаблона можно удалить, если в нем нет своей логики. Метод `configureActions()` не нужен, потому что действие настроено атрибутами. Метод `getAutoWiredParameters()` оставьте пустым: он понадобится для собственных классов.

Авторизация и ограничение HTTP-метода заданы атрибутами над действием. Не настраивайте это же действие одновременно через `configureActions()`, иначе контроллер вернет ошибку `Invalid configuration of actions`.

Создать класс контроллера недостаточно — нужно зарегистрировать точку входа. Для HTTP-контроллера это маршрут в `/local/routes/web.php`. Если файл маршрутов еще не подключен, добавьте секцию `routing` в `/bitrix/.settings.php`, сохранив остальные настройки. Система будет искать пользовательские маршруты в файле `/local/routes/web.php`.

## Границы

- Покрывает: генерацию `make:controller`, атрибуты `Authentication` и `HttpMethod`, маршрут в `/local/routes/web.php`, секцию `routing`, проверку через curl.
- Не покрывает: AJAX-контроллеры и их регистрацию, форматы ответов действия.
- Смежное — `@docs/framework/routing/routing-setup.md`, `@docs/framework/controllers/responses.md`.

## Как выбрать

- Параметр маршрута имеет известный формат — задайте `where()` с регулярным выражением.
- Действие настраивается атрибутами — не дублируйте ту же настройку в `configureActions()`.
- Нужен отдельный подкаталог и пространство имен — укажите контекст через `-C`.

## Параметры

- `-m <module-id>` — модуль, в котором создается контроллер.
- `--actions=get,list` — действия, для каждого создается метод с суффиксом `Action`.
- `-C <context>` — подпространство имен и подкаталог (`Web`, `Ajax`).
- `--no-interaction` — без интерактивных запросов.
- `where('id', '[0-9]+')` — регулярное выражение для параметра маршрута.

## Пример

```php
final class Iblock extends Controller
{
    public function getAutoWiredParameters(): array
    {
        return [];
    }

    #[\Bitrix\Main\Engine\ActionFilter\Attribute\Rule\Authentication]
    #[\Bitrix\Main\Engine\ActionFilter\Attribute\Rule\HttpMethod([HttpMethod::METHOD_GET])]
    public function getAction(int $id = 0): ?array
    {
        if (!Loader::includeModule('iblock'))
        {
            $this->addError(new Error('Iblock module is not installed', 'IBLOCK_MODULE_NOT_INSTALLED'));

            return null;
        }

        // ...
    }
}
```

```php
return static function (RoutingConfigurator $routes)
{
    $routes->get('/content/iblock/{id}/', [Iblock::class, 'get'])
        ->where('id', '[0-9]+');
};
```

```bash prompt="$"
$ curl --request GET \
    --url 'http://localhost/content/iblock/0/' \
    --user 'login:password'
```

## Антипаттерны

### ❌ Дублирование настроек действия атрибутами и `configureActions()`
**Почему плохо:** контроллер возвращает ошибку `Invalid configuration of actions`, и действие не выполняется.
**Как надо:** выбрать один способ настройки — атрибуты или `configureActions()`.

### ❌ Маршрут без ограничения параметра
**Почему плохо:** параметр по умолчанию использует паттерн `[^/]+`, поэтому в действие попадают неожиданные значения.
**Как надо:** задавать `where()` с регулярным выражением под ожидаемый формат.

## Чек-лист

- [ ] Действие настроено атрибутами либо `configureActions()`, но не обоими способами?
- [ ] У параметров маршрута задано ограничение через `where()`?
- [ ] Маршрут зарегистрирован в `/local/routes/web.php`, а секция `routing` добавлена в `.settings.php`?
- [ ] `getAutoWiredParameters()` оставлен пустым массивом?
- [ ] При правке `.settings.php` сохранены остальные настройки?

## Связанные разделы

- @docs/framework/controllers/controller-basics.md — устройство контроллера.
- @docs/framework/routing/routing-setup.md — включение и настройка роутинга.
- @docs/framework/controllers/responses.md — форматы ответов контроллера.
