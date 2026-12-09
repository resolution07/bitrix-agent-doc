---
title: "Защита действий контроллера от CSRF"
description: "Префильтры Authentication, HttpMethod и Csrf в configureActions(): ограничение метода запроса, проверка токена и типичные ошибки настройки."
ai_summary: "Для AJAX-действий контроллера настраивают префильтры: Authentication требует входа, HttpMethod ограничивает методы, Csrf проверяет токен через check_bitrix_sessid(). Указание prefilters заменяет набор по умолчанию, поэтому перечисляют все нужные проверки. BX.ajax.runAction добавляет токен автоматически."
tags: [bitrix, security, csrf, controllers, actionfilter, ajax]
---

# Защита действий контроллера от CSRF

## Описание

Для AJAX-действий контроллера настройте префильтры. Каждый фильтр выполняет
отдельную проверку:

- `Authentication` — требует входа пользователя на сайт;
- `HttpMethod` — ограничивает допустимые HTTP-методы;
- `Csrf` — проверяет токен функцией `check_bitrix_sessid()` и блокирует действие
  при ошибке.

Стандартный набор префильтров контроллера уже включает эти проверки и разрешает
`GET` и `POST`. Для действия, которое меняет данные, оставьте только `POST`.
При задании `prefilters` в `configureActions()` вы заменяете набор по умолчанию,
поэтому перечислите все необходимые проверки.

Метод `BX.ajax.runAction()` автоматически добавляет токен в заголовок
`X-Bitrix-Csrf-Token`. Повторно передавать `sessid` при таком вызове не требуется.

## Границы

- Покрывает: префильтры `Authentication`, `HttpMethod`, `Csrf` в `configureActions()`, область `SCOPE_AJAX`, `BX.ajax.runAction()`.
- Не покрывает: CSRF-токены в обычных формах и атрибут cookie `SameSite`.
- Смежное — `@docs/security/csrf.md`; проверка прав — `@docs/security/access-control-code-checks.md`.

## Как выбрать

- Действие меняет данные — только `POST` через `HttpMethod`.
- Действие доступно только авторизованным — `Authentication`.
- Набор `prefilters` задан вручную — перечислить все нужные фильтры.

## Параметры

- `new Authentication()` — только авторизованные пользователи.
- `new HttpMethod([HttpMethod::METHOD_POST])` — только POST-запросы.
- `new Csrf()` — проверка CSRF-токена. Фильтр работает в области
  `Controller::SCOPE_AJAX`.

Фильтр `Authentication` проверяет только вход пользователя. Права на конкретные
данные проверяйте отдельно в действии: токен не заменяет проверку прав. Для
контроллера, вызванного через HTTP-маршрут вне области `SCOPE_AJAX`, предусмотрите
проверку токена отдельно.

## Пример

Действие `save` принимает только POST-запросы от авторизованного пользователя с
корректным CSRF-токеном:

```php
use Bitrix\Main\Engine\ActionFilter\Authentication;
use Bitrix\Main\Engine\ActionFilter\Csrf;
use Bitrix\Main\Engine\ActionFilter\HttpMethod;
use Bitrix\Main\Engine\Controller;

final class Settings extends Controller
{
    public function configureActions()
    {
        return [
            'save' => [
                'prefilters' => [
                    new Authentication(),
                    new HttpMethod([HttpMethod::METHOD_POST]),
                    new Csrf(),
                ],
            ],
        ];
    }

    public function saveAction()
    {
        // Проверьте права пользователя на изменяемые данные перед сохранением
    }
}
```

## Антипаттерны

### ❌ Перечисление только `Csrf` в `prefilters`

**Почему плохо:** указанный набор заменяет стандартный, поэтому действие теряет
проверку авторизации и ограничение метода. Неавторизованный пользователь или
GET-запрос могут дойти до логики.

**Как надо:** перечислять все нужные фильтры: `Authentication`, `HttpMethod` и
`Csrf`.

### ❌ Действие, меняющее данные, доступно по GET

**Почему плохо:** GET-запросы попадают в логи, историю браузера и заголовок Referer,
а токен в URL раскрывается; такие запросы проще подделать.

**Как надо:** разрешать только `POST` через `HttpMethod([HttpMethod::METHOD_POST])`.

### ❌ Проверка CSRF вместо проверки прав

**Почему плохо:** валидный токен подтверждает источник запроса, но не право
пользователя на объект. Подмена ID в запросе приведет к IDOR.

**Как надо:** после префильтров проверять право на действие с объектом через
контроллер доступа модуля.

## Чек-лист

- [ ] В `prefilters` перечислены `Authentication`, `HttpMethod` и `Csrf`?
- [ ] Действие, меняющее данные, разрешено только по `POST`?
- [ ] После префильтров проверяется право на объект?
- [ ] Для вызова вне `SCOPE_AJAX` проверка токена предусмотрена отдельно?

## Связанные разделы

- @docs/security/csrf.md — CSRF-токены и функции `bitrix_sessid`.
- @docs/security/access-control-code-checks.md — проверка прав в контроллере.
- @docs/security/ssrf.md — защита исходящих запросов.
