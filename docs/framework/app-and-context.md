---
title: "Объект приложения и контекст"
description: "Объект приложения Bitrix\\Main\\Application и контекст текущего запроса: получение экземпляра, доступ к серверу, сайту, языку, запросу и параметрам через getContext()."
ai_summary: "Application::getInstance() возвращает singleton приложения и доступ к ядру, БД и кешу. Контекст (getContext()) дает объект запроса, ответа и серверные параметры. Параметры запроса читаются методом $request->get() и требуют экранирования перед выводом."
tags: [bitrix, d7, application, context, request, server]
---

# Объект приложения и контекст

## Описание

В Bitrix Framework объект приложения предоставляет доступ к ядру, а контекст — к данным текущего запроса. Примеры выполняйте после подключения пролога, который инициализирует ядро.

**Объект приложения** инициализирует ядро и служит точкой входа. Через него можно получить соединение с базой данных и управляемый кэш. Каждое приложение наследует `Bitrix\Main\Application`. Например, `Bitrix\Main\HttpApplication` обрабатывает HTTP-запросы. Приложение реализует шаблон Singleton — создает только один экземпляр объекта в рамках одного запроса.

**Контекст** связан с текущим запросом и содержит объект запроса, ответ и серверные параметры. Базовый класс контекста — `Bitrix\Main\Context`; класс `Bitrix\Main\HttpContext` наследует его для работы с HTTP-запросами. Если приложение — `Bitrix\Main\HttpApplication`, вызов `getContext()` вернет `Bitrix\Main\HttpContext`.

Контекст включает запрос, который содержит переданные параметры и информацию о методе запроса. Запрос — экземпляр класса, наследующего `Bitrix\Main\Request`. Для HTTP-запросов это `Bitrix\Main\HttpRequest`, который предоставляет доступ к параметрам.

## Границы

- Покрывает: `Application::getInstance()`, `getContext()`, `getServer()`, `getSite()`, `getLanguage()`, `getRequest()` и чтение параметров через `$request->get()`.
- Не покрывает: порядок подключения пролога и получение параметров в контроллерах.
- Смежное — `@docs/framework/request-lifecycle/page-structure.md` — структура страницы; `@docs/framework/controllers/request-parameters.md` — параметры в контроллерах.

## Параметры

Методы контекста для данных окружения текущего запроса:

- `getServer()` — возвращает объект `Bitrix\Main\Server` с серверными параметрами. Метод `getDocumentRoot()` этого объекта возвращает путь к корневому каталогу сайта.
- `getSite()` — возвращает строковый идентификатор текущего сайта или `null`, если сайт в контексте не задан.
- `getLanguage()` — возвращает строковый идентификатор текущего языка или `null`, если язык в контексте не задан.
- `getRequest()` — возвращает объект запроса текущего хита.
- `$request->get('имя')` — возвращает параметр из объединенных GET- и POST-данных. При совпадении имен используется значение из POST. Может вернуть строку, массив или `null`, если параметр отсутствует.

## Пример

Получение экземпляра приложения и контекста:

```php
use Bitrix\Main\Application;

$application = Application::getInstance();
```

```php
use Bitrix\Main\Application;

$context = Application::getInstance()->getContext();
```

Серверные параметры и идентификаторы сайта и языка:

```php
use Bitrix\Main\Application;

$context = Application::getInstance()->getContext();
$server = $context->getServer();
$documentRoot = $server->getDocumentRoot();
$siteId = $context->getSite();
$languageId = $context->getLanguage();
```

Получение запроса и параметра:

```php
use Bitrix\Main\Application;

$context = Application::getInstance()->getContext();
$request = $context->getRequest();
```

```php
use Bitrix\Main\Application;

$request = Application::getInstance()->getContext()->getRequest();
$value = $request->get('some_name');
```

Вывод строкового значения параметра в HTML с экранированием:

```php
use Bitrix\Main\Application;
use Bitrix\Main\Text\HtmlFilter;

$request = Application::getInstance()->getContext()->getRequest();
$value = $request->get('some_name');

if (is_string($value))
{
    echo HtmlFilter::encode($value);
}
```

## Антипаттерны

### ❌ Вывод значения `$request->get()` без экранирования
**Почему плохо:** полученное значение не экранировано для HTML и может быть строкой, массивом или `null`. Прямой вывод создает риск XSS и ошибок типов.
**Как надо:** перед выводом проверить тип значения и экранировать строку через `HtmlFilter::encode()`.

## Чек-лист

- [ ] Экземпляр приложения берется через `Application::getInstance()`, а не создается вручную?
- [ ] Параметры читаются через `$request->get()` из контекста?
- [ ] Значение из `get()` проверено на тип перед использованием?
- [ ] Строковое значение экранировано `HtmlFilter::encode()` перед выводом в HTML?
- [ ] Путь к корню сайта получен через `$server->getDocumentRoot()`?

## Связанные разделы

- @docs/framework/request-lifecycle/page-structure.md — жизненный цикл страницы и подключение пролога.
- @docs/framework/request-lifecycle/prolog-before.md — подготовка контекста в служебной части пролога.
- @docs/framework/controllers/request-parameters.md — получение параметров запроса в контроллерах.
