---
title: "Класс контроллера и предполетные фильтры"
description: "Контроллер на основе Bitrix\\Main\\Engine\\Controller: getDefaultPreFilters, Authentication, HttpMethod, Csrf, внедрение LikeService и ошибки через Error."
ai_summary: "Контроллер наследуется от Engine\\Controller. getDefaultPreFilters задает Authentication, HttpMethod POST и Csrf. Действие likeAction получает LikeService через autowire, валидирует ID, вызывает сервис и возвращает состояние. Ошибки добавляют через addError(new Error(...))."
tags: [bitrix, get-started, controllers, actionfilter, csrf, validation]
---

# Класс контроллера и предполетные фильтры

## Описание

Контроллер `User` в файле `/lib/Controller/User.php` управляет действиями для обработки лайков. Он наследуется от `\Bitrix\Main\Engine\Controller` и не содержит бизнес-логику — только маршрутизацию, валидацию и вызов сервиса.

В контроллере два метода: `getDefaultPreFilters` определяет стандартные фильтры для всех действий, а `likeAction` обрабатывает действие лайка пользователя.

## Границы

- Покрывает: `getDefaultPreFilters()`, `ActionFilter\Authentication`, `HttpMethod`, `Csrf`, autowire параметров действия и `addError(new Error())`.
- Не покрывает: правила вызова действий из JavaScript и реализацию сервиса.
- Смежное — `@docs/get-started/controllers/ajax-actions.md`; `@docs/get-started/controllers/service-layer.md`.

## Как выбрать

- Действие только для авторизованных — оставить `Authentication`; публичное — убрать фильтр.
- Действие меняет данные — `HttpMethod POST` и `Csrf`; действие только читает — допустим GET без `Csrf`.

## Параметры

- `ActionFilter\Authentication` — разрешает запросы только авторизованным пользователям.
- `ActionFilter\HttpMethod([HttpMethod::METHOD_POST])` — принимает только POST-запросы.
- `ActionFilter\Csrf` — проверяет CSRF-токен и защищает от подделки запроса.
- `$this->addError(new Error($message))` — добавляет ошибку в ответ.
- Параметры действия `LikeService $service, int $likedUserId` заполняются автоматически по типу и имени.

## Пример

```php
<?php

namespace My\Module\Controller;

use Bitrix\Main\Engine\Controller;
use Bitrix\Main\Engine\ActionFilter;
use Bitrix\Main\Error;
use My\Module\Services\LikeService;

class User extends Controller
{
    /**
     * Настройка фильтров для действий
     *
     * @return array
     */
    protected function getDefaultPreFilters()
    {
        return [
            // Разрешает запросы только авторизованным пользователям
            new ActionFilter\Authentication(),

            // Принимает только POST-запросы
            new ActionFilter\HttpMethod([
                ActionFilter\HttpMethod::METHOD_POST,
            ]),

            // Проверяет CSRF-токен — защищает от подделки запроса
            new ActionFilter\Csrf(),
        ];
    }

    /**
     * Действие для обработки лайков
     *
     * @param LikeService $service
     * @param int $likedUserId
     *
     * @return array|null
     */
    public function likeAction(LikeService $service, int $likedUserId)
    {
        // Базовая валидация: ID должен быть положительным целым
        if ($likedUserId < 1)
        {
            $this->addError(new Error('Неверный ID пользователя'));

            return null;
        }

        // Если лайка нет — добавляем, иначе удаляем
        $isLikeAction = !$service->isLiked($likedUserId);
        if ($isLikeAction)
        {
            $service->likeUser($likedUserId);
        }
        else
        {
            $service->dislikeUser($likedUserId);
        }

        // Возвращаем состояние после изменения
        return [
            'liked' => $isLikeAction,
        ];
    }
}
```

Ответ с полем `liked` используется JavaScript-кодом компонента: по нему переключается внешний вид текста «Нравится».

## Антипаттерны

### ❌ Действие без фильтра `Csrf`
**Почему плохо:** запрос можно подделать с чужого сайта, и действие изменит данные от имени авторизованного пользователя.
**Как надо:** добавлять `ActionFilter\Csrf` в `getDefaultPreFilters` или в фильтры конкретного действия.

### ❌ Действие, меняющее данные, по GET-запросу
**Почему плохо:** GET-запросы кешируются, повторяются браузером и индексируются, поэтому изменение состояния происходит непреднамеренно.
**Как надо:** ограничивать изменяющие действия методом POST через `ActionFilter\HttpMethod`.

### ❌ Валидация параметров внутри сервиса
**Почему плохо:** сервис начинает зависеть от формата HTTP-запроса, а ошибки не попадают в стандартный ответ контроллера.
**Как надо:** проверять входные данные в действии и добавлять ошибки через `addError()`.

## Чек-лист

- [ ] В `getDefaultPreFilters()` включен `ActionFilter\Csrf`?
- [ ] Изменяющие действия ограничены `HttpMethod::METHOD_POST`?
- [ ] Валидация входных данных выполняется в действии, а не в сервисе?
- [ ] Ошибки добавляются через `addError(new Error(...))`?
- [ ] Бизнес-логика вынесена в сервис?

## Связанные разделы

- @docs/get-started/controllers/service-layer.md — сервис бизнес-логики.
- @docs/get-started/controllers/ajax-actions.md — правила вызова действий.
- @docs/security/access-control.md — разграничение прав доступа.
