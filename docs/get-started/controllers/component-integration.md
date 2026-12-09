---
title: "Интеграция контроллера с компонентом"
description: "Как связать контроллер с компонентом: AJAX-вызов из script.js, блок лайка в шаблоне, дополнительный ключ кеша с авторизацией и cookie, ServiceLocator."
ai_summary: "Шаблон получает блок лайка с data-user-id, script.js вызывает BX.ajax.runAction и переключает класс. В class.php в startResultCache передают дополнительный ключ с признаком авторизации и cookie лайков, иначе в кеш попадет состояние первого посетителя. LikeService получают через ServiceLocator."
tags: [bitrix, get-started, controllers, components, cache, servicelocator]
---

# Интеграция контроллера с компонентом

## Описание

Компонент `my:user.card` показывает карточку пользователя. Чтобы добавить лайки, меняют шаблон, скрипт, стили и класс компонента. Пути указываются относительно папки модуля `/local/modules/my.module/`. Если модуль уже установлен, после правок обновите рабочую копию компонента.

## Границы

- Покрывает: AJAX-вызов из `script.js`, блок лайка в шаблоне, дополнительный ключ кеша `startResultCache()` и получение `LikeService` через `ServiceLocator`.
- Не покрывает: фильтры контроллера и реализацию сервиса.
- Смежное — `@docs/get-started/controllers/controller-class.md`; `@docs/get-started/controllers/service-layer.md`.

## Как выбрать

- Состояние зависит от пользователя — включить признаки в `$additionalCacheId`; результат одинаков для всех — кешировать общим ключом.
- Сервис простой — получить по имени класса через Autowire; сервису нужна конфигурация — зарегистрировать в настройках.

## Параметры

- `data-user-id` — идентификатор пользователя, карточку которого лайкают; нужен JavaScript.
- `my-user-card__like-text--liked` — класс внешнего вида активного лайка.
- `startResultCache(false, $additionalCacheId)` — кеширование с дополнительным ключом.
- `ServiceLocator::getInstance()->get(LikeService::class)` — получение сервиса.

Персональные данные должны влиять на идентификатор кеша. Иначе в кеш попадут состояние лайка и признак авторизации первого посетителя, а остальные посетители увидят тот же результат.

Класс `LikeService` не нужно регистрировать в настройках сервисов. В метод `get()` передается полное имя существующего класса, поэтому Service Locator создает его объект в режиме Autowire. Объект повторно используется только в рамках текущего HTTP-запроса. Состояние лайков между запросами сохраняет cookie, а не Service Locator.

## Пример

Блок лайка в шаблоне:

```php
<?php if ($arResult['IS_AUTHORIZED']): ?>
<div class="my-user-card__like-container">
    <span
        class="my-user-card__like-text js-my-user-card-like <?= $additionalUserCardContainers ?>"
        data-user-id="<?= (int)$arParams['USER_ID'] ?>"
    >
        <?= Loc::getMessage('USER_CARD_LIKE_BUTTON') ?>
    </span>
</div>
<?php endif; ?>
```

AJAX-вызов в `script.js`:

```javascript
BX.ajax.runAction(
    'my:module.User.like',
    {
        data: { likedUserId: userId },
    }
).then((response) => {
    if (response.status === 'success')
    {
        if (response.data.liked)
        {
            element.classList.add('my-user-card__like-text--liked');
        }
        else
        {
            element.classList.remove('my-user-card__like-text--liked');
        }
    }
}).catch((response) => {
    console.error('Error:', response.errors);
});
```

Дополнительный ключ кеша и получение сервиса в `class.php`:

```php
$additionalCacheId = [
    'isAuthorized' => $USER->IsAuthorized(),
    'likedUsers' => Context::getCurrent()
        ->getRequest()
        ->getCookie(LikeService::COOKIE_NAME),
];

if ($this->startResultCache(false, $additionalCacheId))
{
    $this->initResult($additionalCacheId['isAuthorized']);
    // ...
}

private function isUserLiked(int $userId): bool
{
    $service = ServiceLocator::getInstance()->get(LikeService::class);

    return $service->isLiked($userId);
}
```

## Антипаттерны

### ❌ Кеш компонента без учета авторизации и cookie лайков
**Почему плохо:** в кеш попадают признак авторизации и состояние лайка первого посетителя, и все остальные видят чужой результат.
**Как надо:** передавать признаки в дополнительный ключ `startResultCache`.

### ❌ Правка только папки `install/components/`
**Почему плохо:** распаковка архива или изменение файлов в папке установки модуля сами по себе не обновляют рабочую копию компонента в `/local/components/`.
**Как надо:** скопировать содержимое `install/components/my/user.card/` в `/local/components/my/user.card/` с заменой файлов или переустановить модуль.

### ❌ Регистрация простого сервиса в настройках ради автозагрузки
**Почему плохо:** лишняя конфигурация усложняет поддержку, хотя Service Locator создает объект по имени класса автоматически.
**Как надо:** передавать полное имя класса в `ServiceLocator::getInstance()->get()`.

## Чек-лист

- [ ] Признак авторизации и cookie лайков входят в `$additionalCacheId`?
- [ ] После правки `install/components/` рабочая копия в `/local/components/` обновлена?
- [ ] `LikeService` получают через `ServiceLocator::getInstance()->get()` по имени класса?
- [ ] Состояние лайков хранится в cookie, а не в сервисе?

## Связанные разделы

- @docs/get-started/controllers/controller-class.md — фильтры и действие.
- @docs/get-started/controllers/service-layer.md — сервис лайков.
- @docs/get-started/components/add-to-page.md — размещение компонента.
