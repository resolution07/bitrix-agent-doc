---
title: "Контроллеры: как работает вызов действия"
description: "Как Bitrix связывает JavaScript-вызов и PHP-метод: папка /lib/Controller/, пространство имен, defaultNamespace и шаблон vendor:module.Controller.action."
ai_summary: "Контроллер обрабатывает AJAX-запросы. Система находит класс по имени действия вида my:module.User.like: первая часть — код модуля, вторая — вторая часть кода, затем имя контроллера и имя метода без суффикса Action. Нужен defaultNamespace в .settings.php и совпадение регистра."
tags: [bitrix, get-started, controllers, ajax, namespace, routing]
---

# Контроллеры: как работает вызов действия

## Описание

Контроллер в Bitrix Framework — это PHP-класс, который обрабатывает AJAX-запросы от браузера. Он получает данные, выполняет бизнес-логику и формирует ответ. В примере в компонент `my:user.card` добавляется функционал лайков: контроллер принимает запросы на добавление и удаление лайков, сохраняет отметки в cookie и возвращает текущее состояние.

Bitrix Framework связывает JavaScript-вызов и PHP-метод по имени — без дополнительной настройки. Это работает, когда соблюдаются три правила:

- контроллер размещен в папке `/lib/Controller/` модуля;
- класс объявлен в правильном пространстве имен;
- действие вызывается по шаблону `vendor:module.ControllerName.actionName`.

В примере модуль называется `my.module`. Framework преобразует его имя в пространство имен: первая часть `my` становится `My`, вторая `module` — `Module`, итого `My\Module`.

## Границы

- Покрывает: вызов `BX.ajax.runAction()`, шаблон `vendor:module.Controller.action`, каталог `/lib/Controller/` и `defaultNamespace`.
- Не покрывает: фильтры контроллера и интеграцию с компонентом.
- Смежное — `@docs/get-started/controllers/controller-class.md`; `@docs/get-started/controllers/component-integration.md`.

## Параметры

Разбор имени действия `my:module.User.like`:

- `my` — первая часть символьного кода модуля `my.module`;
- `module` — вторая часть символьного кода;
- `User` — имя класса контроллера с тем же регистром, что в имени файла;
- `like` — имя метода `likeAction()` без суффикса `Action`.

В результате система находит класс `\My\Module\Controller\User` и запускает метод `likeAction()`.

Сопоставление работает, если в файле модуля `.settings.php` указан параметр `defaultNamespace`. Без этого Bitrix Framework не найдет класс и вернет ошибку.

## Пример

Файл `/lib/Controller/User.php`:

```php
namespace My\Module\Controller;

class User extends \Bitrix\Main\Engine\Controller
{
    public function likeAction()
    {
        // …
    }
}
```

Вызов метода из JavaScript:

```javascript
BX.ajax.runAction('my:module.User.like', { /* данные */ });
```

Настройка `.settings.php` модуля:

```php
<?php
return [
    'controllers' => [
        'value' => [
            'defaultNamespace' => '\\My\\Module\\Controller',
        ],
        'readonly' => true,
    ]
];
```

- `defaultNamespace` должен соответствовать пространству имен контроллера.
- Двойные обратные слеши `\\` — экранирование в PHP-строках.
- `readonly: true` запрещает изменение настроек через интерфейс.

## Антипаттерны

### ❌ Разный регистр в пути файла и в AJAX-вызове
```javascript
// ПЛОХО: файл Controller/User.php, а в вызове user
BX.ajax.runAction('my:module.user.like');
```
**Почему плохо:** на файловых системах с учетом регистра автозагрузка не найдет класс, и вызов завершится ошибкой.
**Как надо:** сохранять регистр `Controller/User.php` в пути и `User` в вызове.

### ❌ Контроллер без `defaultNamespace`
**Почему плохо:** без параметра в `.settings.php` Bitrix Framework не найдет класс контроллера и вернет ошибку.
**Как надо:** указать `defaultNamespace` с полным пространством имен контроллеров модуля.

### ❌ Контроллер вне папки `/lib/Controller/`
**Почему плохо:** автозагрузка и сопоставление имени действия рассчитаны на эту папку, поэтому класс не будет найден.
**Как надо:** размещать контроллеры в `/lib/Controller/` модуля.

## Чек-лист

- [ ] Контроллер лежит в `/lib/Controller/` модуля?
- [ ] В `.settings.php` модуля задан `defaultNamespace`, соответствующий пространству имен?
- [ ] Регистр в `Controller/User.php` и в вызове `User` совпадает?
- [ ] Метод действия называется `likeAction()`, а в вызове указано `like`?
- [ ] Имя вызова построено как `vendor:module.Controller.action`?

## Связанные разделы

- @docs/get-started/controllers/controller-class.md — фильтры и действие контроллера.
- @docs/get-started/controllers/component-integration.md — вызов из компонента.
- @docs/framework/controllers/controller-basics.md — параметры запроса в контроллерах.
