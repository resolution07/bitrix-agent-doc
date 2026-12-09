---
title: "Создание и загрузка корзины"
description: "Создание пустой корзины, загрузка корзины текущего посетителя по FUSER_ID и получение корзины сохраненного заказа."
ai_summary: "Basket::create() создает корзину в памяти, loadItemsForFUser() загружает позиции без ORDER_ID по FUSER_ID и сайту. Корзину заказа получают через Order::getBasket() и отдельно не сохраняют."
tags: [bitrix, sale, basket, fuser, create, load]
---

# Создание и загрузка корзины

## Описание

Пустая корзина нужна, когда заказ формируют без текущей корзины посетителя или позиции собирают отдельно.

`Basket::create()` создает объект корзины в памяти. Записи в базе появятся только после добавления позиций и вызова `save()`.

Чтобы работать с корзиной посетителя, сначала получите `FUSER_ID`. Метод `Fuser::getId()` ищет покупателя в сессии, cookie и текущем пользователе, а если покупателя нет — создает его.

`Basket::loadItemsForFUser()` загружает только позиции, которые еще не связаны с заказом: метод фильтрует строки по `FUSER_ID`, `LID` и пустому `ORDER_ID`.

## Границы

- Покрывает: `Basket::create()`, `Fuser::getId()`, `loadItemsForFUser()` и получение корзины заказа.
- Не покрывает: добавление позиций и изменение корзины заказа.
- Добавление — `@docs/modules/sale/basket/add-items.md`; изменение — `@docs/modules/sale/orders/update/change-basket.md`.

## Как выбрать

- Корзина посетителя — `loadItemsForFUser($fuserId, $siteId)`.
- Корзина собирается заново — `Basket::create($siteId)`.
- Корзина оформленного заказа — `Order::load()` и `getBasket()`.

## Параметры

- `$siteId` — идентификатор сайта, для которого собирается корзина.
- `$fuserId` — внутренний идентификатор покупателя корзины.
- `Fuser::getId(true)` — вернуть `null`, если покупателя нет, и не создавать запись.
- `Order::load($orderId)` — загрузка заказа, корзина доступна через `getBasket()`.

## Пример

Создание пустой корзины:

```php
$siteId = 's1';

$basket = \Bitrix\Sale\Basket::create($siteId);
```

Загрузка корзины текущего посетителя:

```php
$siteId = 's1';
$fuserId = \Bitrix\Sale\Fuser::getId();

$basket = \Bitrix\Sale\Basket::loadItemsForFUser($fuserId, $siteId);
```

Без создания покупателя:

```php
$fuserId = \Bitrix\Sale\Fuser::getId(true);

if ($fuserId === null)
{
    $basket = \Bitrix\Sale\Basket::create($siteId);
}
else
{
    $basket = \Bitrix\Sale\Basket::loadItemsForFUser($fuserId, $siteId);
}
```

Корзина сохраненного заказа:

```php
$order = \Bitrix\Sale\Order::load($orderId);

if (!$order)
{
    throw new \RuntimeException('Заказ не найден');
}

$basket = $order->getBasket();
```

## Антипаттерны

### ❌ Загрузка корзины заказа через `loadItemsForFUser()`
**Почему плохо:** метод возвращает только позиции без `ORDER_ID` и не увидит корзину оформленного заказа.
**Как надо:** загружать заказ через `Order::load()` и получать корзину через `getBasket()`.

### ❌ Изменение корзины заказа без учета отгрузок
**Почему плохо:** при уменьшении количества товара часть может быть уже распределена по отгрузкам, и `setField()` вернет ошибку.
**Как надо:** сначала изменить количество в позициях отгрузок, затем в корзине.

## Чек-лист

- [ ] `loadItemsForFUser()` не используется для корзины заказа?
- [ ] `FUSER_ID` получен через `Fuser::getId()`?
- [ ] При `getId(true)` обработан `null`?
- [ ] Пустая корзина сохраняется только после добавления позиций?
- [ ] Для корзины заказа вызывается `Order::save()`?

## Связанные разделы

- @docs/modules/sale/basket/overview.md — жизненный цикл корзины.
- @docs/modules/sale/basket/add-items.md — добавление позиций.
- @docs/modules/sale/orders/update/change-basket.md — изменение корзины заказа.
