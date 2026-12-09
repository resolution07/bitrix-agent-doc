---
title: "Cookie через AJAX и шифрованные cookie"
description: "Установка cookie из AJAX-действия контроллера с проверкой CSRF, вызов через BX.ajax.runAction и защищенные cookie CryptoCookie с ключом crypto_key."
ai_summary: "AJAX-действие устанавливает cookie через Context::getCurrent()->getResponse()->addCookie(). Действие ограничивают POST и отключают Authentication для гостей, CSRF-фильтр при этом сохраняется. Шифрованные cookie CryptoCookie требуют crypto_key в настройках."
tags: [bitrix, cookies, ajax, controllers, csrf, crypto]
---

# Cookie через AJAX и шифрованные cookie

## Описание

Установка cookie через AJAX выполняется в действии контроллера. Домен не задается явно: `Web\Cookie` использует подходящий домен из настроек сайтов или отправляет cookie без атрибута `Domain`.

Действие доступно гостям и принимает только POST-запросы. Для этого используются атрибуты `DisablePrefilters` с фильтром `Authentication` и `HttpMethod` с методом `POST`. Стандартный CSRF-фильтр контроллера проверяет запрос до выполнения действия, поэтому его отключать не нужно.

Значение из запроса обязательно проверяют: если это не строка или она пуста после `trim()`, действие добавляет ошибку и возвращает `null`. Такой подход защищает от записи в cookie неожиданных данных.

Вызов выполняется на странице сайта с подключенным JS-ядром Bitrix через `BX.ajax.runAction()`. Идентификатор действия строится по схеме `vendor:module.ControllerName.actionName`. Если используется собственный контроллер, замените идентификатор на свой.

Шифрованные cookie `\Bitrix\Main\Web\CryptoCookie` позволяют передавать данные пользователю без раскрытия их содержимого и без изменения. Для шифрования данных ядром необходимо указать `crypto_key` в файле настроек `/bitrix/.settings.php`. Защищенные cookie нельзя прочитать через `getCookie()`: для исходного значения используется `getCookieRaw()`.

## Границы

- Покрывает: установку cookie из AJAX-действия через `addCookie()`, `DisablePrefilters` для гостей, `CryptoCookie` и ключ `crypto_key`.
- Не покрывает: базовые операции с cookie и полный набор параметров cookie.
- Смежное — `@docs/framework/cookies/cookie-basics.md`, `@docs/security/csrf-controller-actions.md`.

## Как выбрать

- Действие должно быть доступно гостям — `DisablePrefilters` только для `Authentication`.
- Действие меняет cookie — оставляйте `Csrf` и ограничьте метод `POST`.
- Значение нельзя раскрывать клиенту — `CryptoCookie` с `crypto_key`.

## Параметры

- `#[DisablePrefilters([AuthenticationFilter::class])]` — действие доступно гостям.
- `#[HttpMethod([HttpMethodFilter::METHOD_POST])]` — только POST-запросы.
- `Context::getCurrent()->getResponse()->addCookie($cookie)` — установка cookie.
- `crypto_key` — ключ шифрования в секции `crypto` файла настроек.

## Пример

```php
#[DisablePrefilters([AuthenticationFilter::class])]
#[HttpMethod([HttpMethodFilter::METHOD_POST])]
public function setCityCookieAction(): ?array
{
    $request = $this->getRequest();
    $city = $request->getPost('city');
    if (!is_string($city) || trim($city) === '')
    {
        $this->addError(new Error('Укажите город'));

        return null;
    }

    $cookie = new Cookie('filter__city', $city, time() + 60 * 60 * 24 * 30);
    Context::getCurrent()->getResponse()->addCookie($cookie);

    return ['message' => 'Cookie успешно добавлена'];
}
```

```javascript
function setCityCookie(city)
{
    return BX.ajax.runAction('my:content.Iblock.setCityCookie', {
        data: { city }
    });
}

setCityCookie('Granada')
    .then((response) => console.log(response.data.message))
    .catch((error) => console.error(error));
```

## Антипаттерны

### ❌ Отключение `Csrf` для действия, меняющего cookie
**Почему плохо:** сторонний сайт сможет подставить пользователю произвольное значение cookie через его браузер.
**Как надо:** оставлять `Csrf` включенным и ограничивать действие методом `POST`.

### ❌ Запись в cookie значения без проверки типа
**Почему плохо:** массив или объект в cookie приведет к ошибке сериализации, а произвольная строка — к неожиданному поведению фильтра.
**Как надо:** проверять `is_string()` и непустое значение после `trim()`.

## Чек-лист

- [ ] Действие ограничено методом `POST`?
- [ ] `Csrf`-фильтр не отключен у действия, меняющего cookie?
- [ ] Значение из запроса проверено через `is_string()` и `trim()`?
- [ ] Ключ `crypto_key` задан в секции `crypto` до использования `CryptoCookie`?
- [ ] Для защищенных cookie используется `getCookieRaw()`, а не `getCookie()`?

## Связанные разделы

- @docs/framework/cookies/cookie-basics.md — базовые операции с cookie.
- @docs/security/csrf-controller-actions.md — CSRF в действиях контроллера.
- @docs/security/cipher.md — шифрование и `crypto_key`.
