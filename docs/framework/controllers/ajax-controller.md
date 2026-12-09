---
title: "AJAX-контроллер и настройка вызовов"
description: "Создание AJAX-контроллера, регистрация пространства имен в .settings.php модуля, формат идентификатора действия и вызов через BX.ajax.runAction."
ai_summary: "AJAX-контроллер регистрируется секцией controllers с defaultNamespace в .settings.php модуля. Идентификатор действия имеет вид vendor:module.ControllerName.actionName. Вызов выполняется через BX.ajax.runAction(), ответ приходит в формате status/data/errors."
tags: [bitrix, controllers, ajax, settings, bx-ajax]
---

# AJAX-контроллер и настройка вызовов

## Описание

Если в проекте нужны только AJAX-вызовы, создавать `Web\Iblock` и настраивать HTTP-маршруты не требуется. Создайте один AJAX-контроллер и зарегистрируйте его пространство имен в `.settings.php`.

AJAX-диспетчер находит контроллер по пространству имен из секции `controllers` и идентификатору действия. Добавьте или обновите секцию `controllers` в файле `/local/modules/my.content/.settings.php`, сохранив остальные настройки файла.

Идентификатор AJAX-действия имеет вид `vendor:module.ControllerName.actionName`. В примере `my:content` соответствует модулю `my.content`, `Iblock` — классу контроллера, а `ping` — методу `pingAction()` без суффикса `Action`.

Сохраняйте регистр имени класса: для класса `Iblock` в файле `Iblock.php` указывайте `Iblock` в AJAX-вызове. Это нужно для автозагрузки на файловых системах с учетом регистра. Имя действия записывайте так же, как имя метода без суффикса: например, `getByCode` для `getByCodeAction()`.

AJAX-действия без собственной настройки фильтров уже используют `Authentication`, `HttpMethod` и `Csrf`: требуют входа пользователя, разрешают `GET` и `POST` и проверяют CSRF-токен. Повторно включать проверку входа не нужно. Для действий, которые изменяют данные, ограничьте допустимый HTTP-метод до `POST`, а проверку прав на конкретные данные добавьте отдельно.

## Границы

- Покрывает: секцию `controllers` в `.settings.php`, `defaultNamespace`, идентификатор `vendor:module.ControllerName.actionName`, вызов `BX.ajax.runAction()`.
- Не покрывает: HTTP-маршруты и рендеринг HTML-ответов, состав и настройку фильтров доступа.
- Смежное — `@docs/framework/controllers/controller-basics.md`, `@docs/framework/filters/security-filters.md`.

## Как выбрать

- Нужны только AJAX-вызовы — достаточно AJAX-контроллера без `Web`-контроллера и HTTP-маршрутов.
- Действие меняет данные — ограничьте его методом `POST`, а не набором `GET` и `POST`.
- Нужно установить cookie из действия — см. `@docs/framework/cookies/cookie-ajax.md`.

## Параметры

- `controllers.value.defaultNamespace` — пространство имен AJAX-контроллеров модуля.
- `controllers.readonly` — защита секции от изменения через API.
- `vendor:module.ControllerName.actionName` — идентификатор действия.
- `data` — объект с параметрами действия в `BX.ajax.runAction()`.

## Пример

```php
<?php

return [
    // Другие настройки модуля
    'controllers' => [
        'value' => [
            'defaultNamespace' => '\\My\\Content\\Infrastructure\\Controller\\Ajax',
        ],
        'readonly' => true,
    ],
];
```

```javascript
BX.ajax.runAction('my:content.Iblock.ping')
    .then((response) => console.log(response));
```

## Антипаттерны

### ❌ Пространство имен без завершающего обратного слеша
**Почему плохо:** диспетчер не сможет собрать полное имя класса, и действие не найдется.
**Как надо:** указывать `defaultNamespace` в виде `'\\Vendor\\Module\\...\\Ajax'` с ведущим слешем.

### ❌ Действие, меняющее данные, с разрешенными `GET` и `POST`
**Почему плохо:** изменение данных через `GET` нарушает семантику HTTP и повышает риск случайных и CSRF-атак.
**Как надо:** ограничивать такие действия методом `POST`.

## Чек-лист

- [ ] `defaultNamespace` указан с ведущим обратным слешем?
- [ ] Регистр имени класса в AJAX-вызове совпадает с именем файла контроллера?
- [ ] Действие, меняющее данные, разрешено только для `POST`?
- [ ] Имя действия записано без суффикса `Action`?
- [ ] Секция `controllers` сохранена вместе с остальными настройками модуля?

## Связанные разделы

- @docs/framework/controllers/controller-basics.md — назначение контроллеров.
- @docs/framework/filters/security-filters.md — `Authentication`, `Csrf`, `HttpMethod`.
- @docs/framework/cookies/cookie-ajax.md — установка cookie из AJAX-действия.
