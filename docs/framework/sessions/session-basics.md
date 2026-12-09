---
title: "Работа с сессиями"
description: "Сессии Bitrix через Application::getSession(): чтение и запись данных, интерфейсы ArrayAccess и SessionInterface, сессионный кеш LocalSessionStorage."
ai_summary: "Сессию получают методом Application::getSession(), объект поддерживает ArrayAccess и SessionInterface. Для временных данных, привязанных к session_id(), используют getLocalSession('category') — SessionLocalStorage на кеше. Ядро сохраняет такие контейнеры в конце хита."
tags: [bitrix, d7, sessions, localstorage, cache]
---

# Работа с сессиями

## Описание

Сессии в Bitrix Framework позволяют сохранять данные между запросами пользователя. Это важно для управления состоянием пользователя и персонализации его опыта на сайте.

Прямое обращение к `$_SESSION` может привести к ошибкам и усложнить поддержку кода. При работе с сессиями используйте объект, возвращаемый методом `\Bitrix\Main\Application::getSession()`. Это обеспечит безопасный и управляемый доступ к данным сессии. Объект поддерживает интерфейсы `\ArrayAccess` и `\Bitrix\Main\Session\SessionInterface`.

Кешируйте данные пользователя, когда это необходимо. Использовать сессию для кеширования не рекомендуется, так как это может замедлить работу и вызвать блокировки. С версии main 20.5.400 доступен альтернативный вариант — создать кеш, привязанный к `session_id()`.

При вызове `\Bitrix\Main\Application::getLocalSession($name)` возвращается экземпляр `\Bitrix\Main\Data\LocalStorage\SessionLocalStorage`. Это элемент кеша, который использует `session_id()` для изоляции данных. Метод рекомендуется использовать, когда необходимо временно хранить данные, специфичные для текущей сессии: корзину покупок или временные настройки.

Если это первое обращение и данных нет, создается пустой контейнер. Если в кеше есть данные по `$name`, контейнер наполняется ими. Ядро автоматически сохраняет все `SessionLocalStorage` в конце хита.

Если кеш файловый, `SessionLocalStorage` использует для хранения `$_SESSION`. Это помогает избежать проблем с контролем и удалением устаревших файлов.

## Границы

- Покрывает: `Application::getSession()`, интерфейсы `ArrayAccess` и `SessionInterface`, `getLocalSession()`, `SessionLocalStorage`.
- Не покрывает: конфигурацию хранения сессий и режимы readonly и separated.
- Смежное — `@docs/framework/sessions/session-storage.md`; `@docs/framework/sessions/session-modes.md`.

## Как выбрать

- Данные живут до конца сессии — `getSession()`; временные данные с привязкой к `session_id()` — `getLocalSession()`.
- Данные нужны только в текущем хите — локальная переменная; между запросами — сессия или хранилище.

## Параметры

- `getSession()` — объект сессии с `ArrayAccess` и `SessionInterface`.
- `has($key)` / `set($key, $value)` / `get($key)` — работа со значениями.
- `getLocalSession($name)` — контейнер `SessionLocalStorage` по имени категории.
- `$name` — категория данных, например `someCategory`.

## Пример

```php
$session = \Bitrix\Main\Application::getInstance()->getSession();
if (!$session->has('foo'))
{
    $session->set('foo', 'bar');
}
echo $session['foo']; //bar
```

```php
$localStorage = \Bitrix\Main\Application::getInstance()->getLocalSession('someCategory');
if (!isset($localStorage['productIds']))
{
    $localStorage->set('productIds', [1, 2, 100]);
    $localStorage->set('price', 42);
}

var_dump($localStorage->get('productIds'));
```

## Антипаттерны

### ❌ Прямая запись в `$_SESSION`
**Почему плохо:** обходит абстракцию сессии, ломается при смене обработчика хранения и усложняет тестирование.
**Как надо:** использовать объект `Application::getSession()`.

### ❌ Хранение больших объемов данных в сессии
**Почему плохо:** растет размер сессии, появляются блокировки и замедление запросов.
**Как надо:** использовать `SessionLocalStorage` или управляемый кеш с привязкой к пользователю.

## Исключения и legacy

- Прямая запись в `$_SESSION` — не используйте: обходит абстракцию сессии и ломает смену обработчика хранения.

## Чек-лист

- [ ] Работа с сессией идет через `Application::getSession()`, а не через `$_SESSION`?
- [ ] Категория `getLocalSession()` задана осмысленным именем?
- [ ] В сессии не хранятся большие объемы данных?
- [ ] Персональные данные не кешируются в общий ключ без привязки к пользователю?

## Связанные разделы

- @docs/framework/sessions/session-storage.md — где хранить сессии.
- @docs/framework/sessions/session-modes.md — неблокирующие и виртуальные сессии.
- @docs/performance/separated-session.md — разделенный режим сессии.
