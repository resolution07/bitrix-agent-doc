---
title: "Сервис бизнес-логики контроллера"
description: "Пример сервиса LikeService для контроллера: хранение лайков в cookie, Json::encode, работа с Context и методы isLiked, likeUser, dislikeUser."
ai_summary: "Бизнес-логику выносят из контроллера в сервис. LikeService хранит идентификаторы лайкнутых пользователей в cookie как JSON, читает их через Context::getCurrent()->getRequest()->getCookie и записывает через getResponse()->addCookie. Некорректный JSON обрабатывается исключением ArgumentException."
tags: [bitrix, get-started, controllers, services, cookie, json]
---

# Сервис бизнес-логики контроллера

## Описание

Контроллер не содержит бизнес-логику — только маршрутизацию, валидацию и вызов сервиса. Логику работы с лайками реализует класс `LikeService` в файле `/lib/Services/LikeService.php` модуля.

Класс содержит константу `COOKIE_NAME` — имя cookie для хранения `ID` пользователей, в чьих карточках поставлены лайки, и методы:

- `isLiked` — проверяет, поставлен ли лайк в карточке пользователя с идентификатором `userId`;
- `likeUser` — добавляет идентификатор пользователя в список; если пользователь уже в списке, он не будет добавлен повторно;
- `dislikeUser` — удаляет идентификатор пользователя из списка;
- `getLikedUsersIds` — извлекает и декодирует список идентификаторов из cookie;
- `setLikedUsersIds` — кодирует массив идентификаторов в JSON и сохраняет его в cookie на 30 дней.

## Границы

- Покрывает: сервис `LikeService` в `/lib/Services/`, `isLiked()`, `likeUser()`, `dislikeUser()`, хранение в cookie через `Context` и `Json`.
- Не покрывает: контроллер и его фильтры, вызов действия.
- Смежное — `@docs/get-started/controllers/controller-class.md`; `@docs/framework/app-and-context.md`.

## Как выбрать

- Список идентификаторов небольшой — хранить в cookie; объем большой — вынести в хранилище с TTL.
- Состояние нужно анонимным пользователям — cookie; только авторизованным — сессия или хранилище.

## Параметры

- `Context::getCurrent()->getRequest()->getCookie($name)` — чтение cookie.
- `Context::getCurrent()->getResponse()->addCookie(new Cookie(...))` — запись cookie.
- `Cookie($name, $value, $expires)` — объект cookie; третий аргумент задает время жизни.
- `Json::decode($value)` / `Json::encode($array)` — преобразование JSON.
- `ArgumentException` — исключение при некорректном JSON.

## Пример

```php
<?php

namespace My\Module\Services;

use Bitrix\Main\ArgumentException;
use Bitrix\Main\Context;
use Bitrix\Main\Web\Cookie;
use Bitrix\Main\Web\Json;

class LikeService
{
    public const COOKIE_NAME = 'liked_users';

    public function isLiked(int $userId): bool
    {
        return in_array($userId, $this->getLikedUsersIds(), true);
    }

    public function likeUser(int $userId): void
    {
        $likedUsers = $this->getLikedUsersIds();
        $likedUsers[] = $userId;

        $this->setLikedUsersIds(
            array_values(array_unique($likedUsers))
        );
    }

    public function dislikeUser(int $userId): void
    {
        $likedUsers = array_filter($this->getLikedUsersIds(), static fn($i) => (int)$i !== $userId);

        $this->setLikedUsersIds(
            array_values(array_unique($likedUsers))
        );
    }

    private function getLikedUsersIds(): array
    {
        try
        {
            $cookieValue = Context::getCurrent()->getRequest()->getCookie(self::COOKIE_NAME);
            if (empty($cookieValue))
            {
                return [];
            }

            $value = Json::decode($cookieValue);
            if (!is_array($value))
            {
                return [];
            }

            return array_map('intval', $value);
        }
        catch (ArgumentException)
        {
            return [];
        }
    }

    private function setLikedUsersIds(array $likedUsers): void
    {
        Context::getCurrent()->getResponse()->addCookie(
            new Cookie(
                self::COOKIE_NAME,
                Json::encode($likedUsers),
                time() + 60 * 60 * 24 * 30 // 30 дней
            )
        );
    }
}
```

## Антипаттерны

### ❌ Хранение лайков в сессии без учета анонимных пользователей
**Почему плохо:** сессия привязана к конкретному браузеру и пользователю, а при разделенном режиме часть данных живет в cookies; логика лайков становится непредсказуемой.
**Как надо:** явно хранить список в отдельной cookie через `Cookie` и `Json`, как в примере.

### ❌ `unserialize()` пользовательских cookie
**Почему плохо:** недоверенные данные из cookie могут создать объект и привести к выполнению кода.
**Как надо:** использовать `Json::decode()` и проверять, что результат — массив.

### ❌ Бизнес-логика в контроллере
**Почему плохо:** код становится трудно тестировать, а действие раздувается проверками и сохранением данных.
**Как надо:** выносить работу с данными в сервис и вызывать его из действия.

## Исключения и legacy

- `unserialize()` для пользовательских cookie — не используйте: недоверенные данные могут создать объект и выполнить код.

## Чек-лист

- [ ] Данные из cookie разбираются через `Json::decode()` с проверкой массива?
- [ ] `unserialize()` не применяется к значениям cookie?
- [ ] Бизнес-логика находится в сервисе, а не в контроллере?
- [ ] Cookie записывается через `Context::getCurrent()->getResponse()->addCookie()`?
- [ ] Срок жизни cookie задан третьим аргументом `Cookie`?

## Связанные разделы

- @docs/get-started/controllers/controller-class.md — контроллер и фильтры.
- @docs/get-started/controllers/ajax-actions.md — вызов действия.
- @docs/framework/app-and-context.md — контекст и параметры запроса.
