---
title: "Подписки на поступление товара"
description: "SubscribeManager::addSubscribe, проверка активной подписки, деактивация и удаление, unSubscribe и запуск уведомлений runAgentToSendNotice."
ai_summary: "Подписку оформляют через SubscribeManager::addSubscribe с контактом, товаром, сайтом и типом контакта. Активность проверяют по DATE_TO, отключают deactivateSubscription, удаляют deleteManySubscriptions, а уведомления запускает runAgentToSendNotice."
tags: [bitrix, catalog, subscribe, notifications, stock]
---

# Подписки на поступление товара

## Описание

С помощью подписок покупатели получают уведомления, когда отсутствующий товар
снова появляется на складе.

**Оформление.** Создают экземпляр `\Bitrix\Catalog\Product\SubscribeManager`
и вызывают `addSubscribe()` с параметрами: `USER_CONTACT` (email или телефон),
`ITEM_ID` (товар или предложение), `SITE_ID`, `CONTACT_TYPE`
(из `\Bitrix\Catalog\SubscribeTable`) и `USER_ID` для авторизованного
пользователя. Для гостей поле `USER_ID` не передают. Метод возвращает
идентификатор подписки или `false`; текст ошибки получают через `getErrors()`.

**Проверка.** Активной считается запись, у которой `DATE_TO` не заполнена
или дата окончания еще не наступила. `addSubscribe()` тоже проверяет дубли
активных подписок: если подписка с тем же контактом уже есть, метод вернет
`false`.

**Отключение и удаление.** `deactivateSubscription([$id])` записывает
в `DATE_TO` текущую дату. `deleteManySubscriptions([$id], $productId)` удаляет
подписку с проверкой доступа: администратор может удалить любую,
авторизованный пользователь — свою, гость — доступную по токену в сессии.
Для ссылки отписки из письма используют `unSubscribe()`.

**Уведомления.** При смене доступности с `N` на `Y` модуль помечает подписки
флагом `NEED_SENDING = 'Y'`. Вручную очередь запускает
`SubscribeTable::runAgentToSendNotice($productId)`.

## Границы

- Покрывает: `SubscribeManager::addSubscribe()`, проверку активной подписки по `DATE_TO`, `deactivateSubscription()`, `deleteManySubscriptions()`, `unSubscribe()`, `runAgentToSendNotice()`.
- Не покрывает: поля таблицы подписок и историю просмотров товаров.
- Поля подписок — `@docs/modules/catalog/architecture/subscriptions.md`; смена доступности — `@docs/modules/catalog/prices/availability-stock.md`.

## Как выбрать

- Подписку оформляет гость — передают только `USER_CONTACT` и `CONTACT_TYPE`.
- Подписку оформляет авторизованный пользователь — дополнительно передают `USER_ID`.

## Параметры

- `USER_CONTACT`, `CONTACT_TYPE`, `USER_ID` — контакт и пользователь.
- `ITEM_ID`, `SITE_ID` — товар и сайт.
- `DATE_TO` — дата окончания подписки.
- `NEED_SENDING` — флаг отправки уведомления.
- `runAgentToSendNotice()` — постановка уведомлений в очередь.

## Пример

```php
$subscribeManager = new \Bitrix\Catalog\Product\SubscribeManager;

$subscribeId = $subscribeManager->addSubscribe([
    'USER_CONTACT' => 'client@example.ru',
    'ITEM_ID'      => $productId,
    'SITE_ID'      => 's1',
    'CONTACT_TYPE' => \Bitrix\Catalog\SubscribeTable::CONTACT_TYPE_EMAIL,
    'USER_ID'      => 15,
]);

if (!$subscribeId)
{
    $error = current($subscribeManager->getErrors());
    $message = $error ? $error->getMessage() : 'Не удалось добавить подписку';

    throw new \RuntimeException($message);
}
```

Постановка уведомлений в очередь:

```php
if (!\Bitrix\Catalog\SubscribeTable::runAgentToSendNotice($productId))
{
    throw new \RuntimeException('Не удалось поставить уведомления в очередь');
}
```

## Антипаттерны

### ❌ Создание подписки без проверки активной
**Почему плохо:** у пользователя появляются дубли, и он получает несколько
писем об одном товаре.
**Как надо:** проверять `ITEM_ID`, `USER_CONTACT`, `CONTACT_TYPE` и `DATE_TO`
или полагаться на проверку `addSubscribe()`.

### ❌ `USER_ID` для гостя
**Почему плохо:** подписка привязывается к несуществующему или чужому
пользователю.
**Как надо:** для гостей передавать только `USER_CONTACT` и `CONTACT_TYPE`.

### ❌ Прямая установка `NEED_SENDING` в базе
**Почему плохо:** агент отправки не будет добавлен, письма не уйдут.
**Как надо:** `runAgentToSendNotice($productId)`.

## Чек-лист

- [ ] `addSubscribe()` получает `USER_CONTACT`, `ITEM_ID`, `SITE_ID` и `CONTACT_TYPE`?
- [ ] Для гостя `USER_ID` не передается?
- [ ] Активность подписки проверяется по `DATE_TO`?
- [ ] Уведомления ставятся в очередь через `runAgentToSendNotice()`?
- [ ] `NEED_SENDING` не выставляется прямой записью в базу?

## Связанные разделы

- @docs/modules/catalog/architecture/subscriptions.md — поля подписок.
- @docs/modules/catalog/prices/availability-stock.md — смена доступности.
- @docs/modules/catalog/architecture/sale-integration.md — корзина и заказ.
