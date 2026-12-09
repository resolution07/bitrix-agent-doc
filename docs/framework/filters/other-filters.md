---
title: "Фильтры ответа: CloseSession, Cors, ContentType"
description: "Фильтр CloseSession для закрытия сессии, Cors для заголовков Access-Control и ContentType для ограничения допустимых типов контента."
ai_summary: "CloseSession закрывает сессию перед действием и повышает производительность, но изменения в сессии после этого не сохранятся. Cors устанавливает Access-Control-Allow-Origin и Credentials. ContentType разрешает действие только для указанных content-type."
tags: [bitrix, controllers, filters, cors, content-type, session]
---

# Фильтры ответа: CloseSession, Cors, ContentType

## Описание

`\Bitrix\Main\Engine\ActionFilter\CloseSession` закрывает сессию перед выполнением действия. Полезен для повышения производительности, когда изменения в сессии не требуются. Будьте внимательны: изменения в сессии после закрытия не сохранятся. Аргумент `$enabled` включает фильтр, по умолчанию `true`.

`\Bitrix\Main\Engine\ActionFilter\Cors` устанавливает заголовки для управления CORS. Используется, когда требуется доступ к ресурсам с другого домена. Аргумент `$origin` задает заголовок `Access-Control-Allow-Origin` (по умолчанию `null`), `$credentials` устанавливает `Access-Control-Allow-Credentials` (по умолчанию `false`). Cors — постфильтр, его подключают через `Postfilters` или `postfilters`.

`\Bitrix\Main\Engine\ActionFilter\ContentType` разрешает выполнение действия только для допустимых `content-type`. Полезен для корректной обработки данных в зависимости от типа контента, например JSON. Аргумент `$allowedTypes` — допустимые типы, например `['application/json']`.

Каждый фильтр имеет аналог в виде атрибута: `#[CloseSession]`, `#[Cors]`, а для ContentType используется `Prefilters` с объектом фильтра. Атрибуты задают те же параметры, что и конструкторы фильтров.

Не включайте `CloseSession` в действие, которое записывает данные в сессию, — например, корзину или пошаговую форму. Закрытие сессии произойдет до выполнения действия, и запись потеряется без ошибки.

## Границы

- Покрывает: `CloseSession`, `Cors`, `ContentType`, их аргументы `$enabled`, `$origin`, `$credentials`, `$allowedTypes` и аналоги-атрибуты.
- Не покрывает: фильтры доступа `HttpMethod`, `Authentication`, `Csrf`, `Scope`.
- Смежное — `@docs/framework/filters/filters-overview.md`, `@docs/framework/sessions/session-basics.md`.

## Как выбрать

- Действие не пишет в сессию — можно включить `CloseSession`.
- Нужен кросс-доменный доступ — `Cors` как постфильтр с конкретным `origin`.
- Действие принимает только JSON — `ContentType` с `['application/json']` в префильтрах.

## Параметры

- `CloseSession::$enabled` — по умолчанию `true`.
- `Cors::$origin` — заголовок `Access-Control-Allow-Origin`.
- `Cors::$credentials` — заголовок `Access-Control-Allow-Credentials`.
- `ContentType::$allowedTypes` — список допустимых типов контента.

## Пример

```php
final class Entity extends \Bitrix\Main\Engine\Controller
{
    #[Postfilters([
        new Cors()
    ])]
    public function indexAction()
    {
        // ...
    }
}
```

```php
final class Entity extends \Bitrix\Main\Engine\Controller
{
    #[Prefilters([
        new ContentType([
            'application/json',
        ])
    ])]
    public function indexAction()
    {
        // ...
    }
}
```

## Антипаттерны

### ❌ `CloseSession` в действии, которое пишет в сессию
**Почему плохо:** сессия закрывается до выполнения действия, и изменения не сохраняются без сообщения об ошибке.
**Как надо:** не подключать `CloseSession` к действиям, работающим с сессией.

### ❌ `Cors` с `origin: '*'` и `credentials: true`
**Почему плохо:** браузер отклонит такой ответ, а при неверной настройке возможна утечка данных авторизованных пользователей.
**Как надо:** указывать конкретный доверенный origin при передаче credentials.

## Чек-лист

- [ ] `CloseSession` не подключен к действию, которое пишет в сессию?
- [ ] `Cors` добавлен как постфильтр, а не префильтр?
- [ ] При `credentials: true` указан конкретный `origin`, а не `*`?
- [ ] `ContentType` перечисляет реально допустимые типы контента?
- [ ] Атрибут и объект фильтра задают одинаковые параметры?

## Связанные разделы

- @docs/framework/filters/filters-overview.md — подключение фильтров.
- @docs/framework/sessions/session-basics.md — работа с сессией.
- @docs/security/csrf.md — общая защита от CSRF.
