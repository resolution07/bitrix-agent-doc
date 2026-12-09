---
title: "Подписки на товар и история просмотров"
description: "SubscribeTable: контакт, тип контакта, сайт и флаг NEED_SENDING; CatalogViewedProductTable с FUSER_ID, PRODUCT_ID и getProductsMap."
ai_summary: "SubscribeTable хранит подписки на появление товара: контакт, тип контакта, товар, сайт и флаг NEED_SENDING. При смене доступности с N на Y модуль помечает подписки и запускает агент отправки. CatalogViewedProductTable хранит просмотры и связывает предложение с родителем через getProductsMap()."
tags: [bitrix, catalog, subscribe, viewed-products, notifications]
---

# Подписки на товар и история просмотров

## Описание

Класс `Bitrix\Catalog\SubscribeTable` хранит подписки на появление товара.
Подписка связывает товар, контакт пользователя и сайт.

Поля подписки: `DATE_FROM` (начало), `DATE_TO` (окончание), `USER_CONTACT`
(контакт для уведомления; для встроенного типа — e-mail), `CONTACT_TYPE`
(встроенный `CONTACT_TYPE_EMAIL` имеет значение `1`), `USER_ID`, `ITEM_ID`
(товар или предложение), `NEED_SENDING`, `SITE_ID`, `LANDING_SITE_ID`.

Когда доступность товара меняется с `N` на `Y`, модуль может пометить активные
подписки флагом `NEED_SENDING = 'Y'` и запустить агент отправки уведомлений.
Подписка работает, если для товара разрешено поле `SUBSCRIBE` или это
разрешение берется из настройки модуля.

Класс `Bitrix\Catalog\CatalogViewedProductTable` хранит историю просмотров:
`FUSER_ID` (посетитель из модуля `sale`), `DATE_VISIT`, `PRODUCT_ID`,
`ELEMENT_ID` (родительский элемент), `SITE_ID`, `VIEW_COUNT`, `RECOMMENDATION`.
Для товара с предложениями история может хранить два идентификатора: выбранное
предложение и родительский товар. Метод `getProductsMap()` возвращает массив,
где ключ — идентификатор переданного товара или предложения, а значение —
идентификатор родительского товара.

## Границы

- Покрывает: `SubscribeTable` — контакт, `CONTACT_TYPE`, `ITEM_ID`, `NEED_SENDING`, `SITE_ID`; `CatalogViewedProductTable` и `getProductsMap()`.
- Не покрывает: сценарий оформления подписки и смену доступности товара.
- Оформление подписки — `@docs/modules/catalog/prices/subscriptions.md`; доступность — `@docs/modules/catalog/architecture/availability.md`.

## Как выбрать

- Подписку оформляет гость — передают `USER_CONTACT` и `CONTACT_TYPE`.
- Подписку оформляет авторизованный пользователь — дополнительно передают `USER_ID`.

## Параметры

- `USER_CONTACT`, `CONTACT_TYPE`, `USER_ID` — контакт и пользователь.
- `ITEM_ID`, `SITE_ID`, `DATE_FROM`, `DATE_TO` — товар, сайт и срок подписки.
- `NEED_SENDING` — флаг необходимости уведомления.
- `FUSER_ID`, `PRODUCT_ID`, `ELEMENT_ID`, `VIEW_COUNT` — просмотры.

## Пример

```php
$subscribeRow = \Bitrix\Catalog\SubscribeTable::getList([
    'select' => ['ID', 'ITEM_ID', 'USER_CONTACT', 'DATE_TO', 'NEED_SENDING'],
    'filter' => [
        '=ITEM_ID' => $productId,
        '=USER_CONTACT' => 'client@example.ru',
        '=CONTACT_TYPE' => \Bitrix\Catalog\SubscribeTable::CONTACT_TYPE_EMAIL,
        [
            'LOGIC' => 'OR',
            '=DATE_TO' => false,
            '>DATE_TO' => new \Bitrix\Main\Type\DateTime(),
        ],
    ],
    'limit' => 1,
])->fetch();
```

## Антипаттерны

### ❌ Проверка подписки без учета `DATE_TO`
**Почему плохо:** истекшая подписка считается активной, и пользователь
не сможет подписаться заново.
**Как надо:** учитывать `DATE_TO = null` или дату больше текущей.

### ❌ `USER_ID` для гостя
**Почему плохо:** подписка привяжется к несуществующему пользователю
или к чужому аккаунту.
**Как надо:** для гостей передавать только `USER_CONTACT` и `CONTACT_TYPE`.

### ❌ Расчет рекомендаций без связи предложения и родителя
**Почему плохо:** в истории просмотров предложение и товар — разные записи,
блок рекомендаций покажет не тот объект.
**Как надо:** использовать `getProductsMap()` для получения родителя.

## Чек-лист

- [ ] Активность подписки проверяется по `DATE_TO`?
- [ ] Для гостя `USER_ID` не передается?
- [ ] `ITEM_ID` указывает на предложение, если товар продается вариантами?
- [ ] Просмотры предложения связываются с родителем через `getProductsMap()`?
- [ ] `NEED_SENDING` ставится модулем, а не прямой записью в базу?

## Связанные разделы

- @docs/modules/catalog/prices/subscriptions.md — управление подписками.
- @docs/modules/catalog/architecture/availability.md — смена доступности.
- @docs/modules/catalog/architecture/sale-integration.md — связь с заказами.
