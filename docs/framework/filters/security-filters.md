---
title: "Фильтры доступа: HttpMethod, Authentication, Csrf, Scope"
description: "Аргументы и поведение фильтров HttpMethod, Authentication с редиректом на /auth/, Csrf с токеном sessid и Scope с областями AJAX и REST."
ai_summary: "HttpMethod ограничивает допустимые HTTP-методы, по умолчанию только GET. Authentication возвращает 401 или редиректит на /auth/?backurl=. Csrf проверяет токен sessid. Scope блокирует действие вне указанных областей."
tags: [bitrix, controllers, filters, authentication, csrf, http-method, scope]
---

# Фильтры доступа: HttpMethod, Authentication, Csrf, Scope

## Описание

`\Bitrix\Main\Engine\ActionFilter\HttpMethod` проверяет HTTP-метод действия и блокирует выполнение, если метод не разрешен. Аргумент `$allowedMethods` — список допустимых методов, по умолчанию `[HttpMethod::METHOD_GET]`. При создании фильтра без аргументов `new HttpMethod()` разрешает только `GET`. Стандартный контроллер в `getDefaultPreFilters()` явно передает `GET` и `POST`. Метод `BX.ajax.runAction()` по умолчанию отправляет `POST`, поэтому при самостоятельной настройке добавьте `HttpMethod::METHOD_POST`.

`\Bitrix\Main\Engine\ActionFilter\Authentication` проверяет аутентификацию пользователя и блокирует действие, если проверка не пройдена. Без редиректа фильтр возвращает HTTP-статус 401. С включенным редиректом (`$enableRedirect = true`) фильтр перенаправляет пользователя на страницу `/auth/?backurl=<текущий URL>` для не-AJAX-запросов.

`\Bitrix\Main\Engine\ActionFilter\Csrf` проверяет наличие и корректность CSRF-токена. Работает в области `Controller::SCOPE_AJAX` и использует `check_bitrix_sessid()`. Аргументы: `$enabled` (по умолчанию `true`), `$tokenName` (по умолчанию `'sessid'`), `$returnNew` (по умолчанию `true`).

`\Bitrix\Main\Engine\ActionFilter\Scope` блокирует действия для определенного scope. Аргумент `$scopes` — перечисление допустимых областей, например `Scope::AJAX | Scope::REST`.

Указать другой URL для перенаправления гостя нельзя. Для этого создают собственный префильтр с проверкой в `onBeforeAction()` и вызовом `LocalRedirect()`.

## Границы

- Покрывает: `HttpMethod`, `Authentication` с редиректом на `/auth/?backurl=`, `Csrf` с токеном `sessid`, `Scope` с областями AJAX и REST.
- Не покрывает: `CloseSession`, `Cors`, `ContentType` и общий набор фильтров контроллера.
- Смежное — `@docs/framework/filters/filters-overview.md`, `@docs/framework/filters/filter-modifiers.md`.

## Как выбрать

- Действие вызывается через `BX.ajax.runAction()` — добавьте `HttpMethod::METHOD_POST`.
- Гость должен получить редирект — `Authentication` с `$enableRedirect = true`.
- Нужен свой URL редиректа — собственный префильтр с `LocalRedirect()`.
- Действие доступно только в AJAX — `Scope::AJAX`.

## Параметры

- `HttpMethod::$allowedMethods` — по умолчанию `[METHOD_GET]`.
- `Authentication::$enableRedirect` — по умолчанию `false`.
- `Csrf::$enabled`, `$tokenName`, `$returnNew`.
- `Scope::$scopes` — например, `Scope::AJAX | Scope::REST`.

## Пример

```php
final class Entity extends \Bitrix\Main\Engine\Controller
{
    #[Prefilters([
        new HttpMethod([
            HttpMethod::METHOD_GET,
            HttpMethod::METHOD_POST,
        ]),
    ])]
    public function indexAction()
    {
        // ...
    }
}
```

```php
#[\Bitrix\Main\Engine\ActionFilter\Attribute\Rule\Csrf(
    tokenName: 'sessid',
    returnNew: false,
)]
public function indexAction()
{
    // ...
}
```

## Антипаттерны

### ❌ `new HttpMethod()` для AJAX-действия
**Почему плохо:** фильтр без аргументов разрешает только `GET`, а `BX.ajax.runAction()` отправляет `POST`, поэтому действие блокируется.
**Как надо:** явно добавлять `HttpMethod::METHOD_POST`.

### ❌ Отключение `Csrf` для изменяющего действия
**Почему плохо:** сторонний сайт может отправить запрос от имени пользователя.
**Как надо:** оставлять `Csrf` включенным и ограничивать действие методом `POST`.

## Чек-лист

- [ ] Для AJAX-действия `HttpMethod` разрешает `POST`?
- [ ] `Csrf` не отключен у действия, меняющего данные?
- [ ] `new HttpMethod()` без аргументов не используется для POST-действия?
- [ ] `Authentication` с редиректом не применяется к AJAX-запросам?
- [ ] `Scope` перечисляет только нужные области?

## Связанные разделы

- @docs/security/csrf-controller-actions.md — CSRF в контроллерах.
- @docs/framework/filters/filters-overview.md — наборы фильтров.
- @docs/framework/filters/filter-modifiers.md — собственный префильтр.
